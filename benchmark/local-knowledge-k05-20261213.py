#!/usr/bin/env python3
"""K05 native full-library acceptance; reuse B15-D runner, one model load."""
import datetime as dt
import json
import os
import pathlib
import shlex
import signal
import subprocess as sp
import time
import tempfile

P = pathlib.Path
os.umask(0o077)
STAMP = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
ROOT = P("/root/skynet-research-batch") / STAMP
ROOT.mkdir(parents=True, exist_ok=False)
REMOTE = "/root/skynet-research/batch-" + STAMP
BASE = ""
PORT = 0
H = "/root/.local/bin/hermes"
ORIGINAL = None
ENVPATH = "/root/.local/bin:/usr/local/bin:/usr/local/cuda-13.5/bin:/usr/bin:/bin"
STRATA = ["/root/.local/bin/strata", "launch"]
GEMMA = "llama-server-gemma-optimized.service"
UNIT = "skynet-research-" + STAMP.lower()
CURRENT = None
LOW = 0

def log(msg):
    line = dt.datetime.now(dt.timezone.utc).isoformat() + " " + str(msg)
    print(line, flush=True)
    with (ROOT / "progress.log").open("a") as f:
        f.write(line + "\n")

def ct(n, *args):
    return ["pct", "exec", str(n), "--", *map(str,args)]

def run(args, timeout=30, check=True, data=None):
    r = sp.run(args, input=data, text=True, stdout=sp.PIPE,
               stderr=sp.PIPE, timeout=timeout)
    if check and r.returncode:
        raise RuntimeError(f"rc={r.returncode} {shlex.join(args)}: {r.stderr[-2000:]} {r.stdout[-2000:]}")
    return r

def put(path, obj):
    P(path).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n")

def cat(n, path):
    return run(ct(n, "cat", path)).stdout

def mem(s):
    return {k.rstrip(":"): int(v.split()[0]) for k,v in
            (line.split(":",1) for line in s.splitlines() if ":" in line)
            if v.strip() and v.split()[0].isdigit()}

def sample(d):
    global LOW
    h = mem(P("/proc/meminfo").read_text())
    c = mem(cat(250, "/proc/meminfo"))
    g = run(ct(250, "/usr/local/bin/nvidia-smi",
               "--query-gpu=memory.used,memory.total,utilization.gpu,temperature.gpu",
               "--format=csv,noheader,nounits"), timeout=8, check=False)
    rec = {"time":time.time(),"host_available_kib":h["MemAvailable"],
           "ct_available_kib":c["MemAvailable"],"host_swap_free_kib":h["SwapFree"],
           "ct_swap_free_kib":c["SwapFree"],"gpu":g.stdout.strip()}
    with (d / "resources.jsonl").open("a") as f:
        f.write(json.dumps(rec)+"\n")
    LOW = LOW + 1 if h["MemAvailable"] < 12*1024**2 or c["MemAvailable"] < 4*1024**2 else 0
    if LOW >= 2:
        raise MemoryError("Memory guard: host <12GiB or CT250 <4GiB available on two samples")

def watched(args, d, filename, limit):
    t = time.monotonic()
    with (d / filename).open("w") as f:
        p = sp.Popen(args, stdout=f, stderr=sp.STDOUT, start_new_session=True)
        try:
            while p.poll() is None:
                if time.monotonic()-t > limit:
                    raise TimeoutError(shlex.join(args[:5]))
                sample(d)
                time.sleep(3)
            return p.returncode
        finally:
            if p.poll() is None:
                os.killpg(p.pid, signal.SIGTERM)
                try: p.wait(timeout=8)
                except sp.TimeoutExpired:
                    os.killpg(p.pid, signal.SIGKILL)
                    p.wait()

def idle():
    for _ in range(30):
        ss = run(ct(250,"ss","-H","-ltn","sport >= :8080 and sport <= :8135")).stdout.strip()
        gpu = run(ct(250,"/usr/local/bin/nvidia-smi",
                     "--query-compute-apps=pid,used_gpu_memory",
                     "--format=csv,noheader,nounits")).stdout.strip()
        if not ss and not gpu:
            return
        time.sleep(2)
    raise RuntimeError("Research port or GPU still occupied; not killing unknown processes")

def strata(*args):
    return ct(250,"env","PATH="+ENVPATH,*STRATA,*args)

def stop(profile):
    if profile in ("N11-T","S11"):
        run(strata("--stop","--preset","N11" if profile=="N11-T" else "S11"),timeout=90,check=False)
    else:
        run(ct(250,"systemctl","stop",UNIT+"-"+str(PORT)+"-"+profile.lower()+".service"),
            timeout=90,check=False)
    idle()

def server(profile, cmd, d, cwd="/root"):
    put(d/"command.json",cmd)
    unit = UNIT+"-"+str(PORT)+"-"+profile.lower()
    run(ct(250,"systemd-run","--unit="+unit,
           "--property=KillMode=control-group","--property=LimitMEMLOCK=34359738368",
           "--working-directory="+cwd,"--setenv=PATH="+ENVPATH,
           "--setenv=LD_LIBRARY_PATH=/usr/local/cuda-13.5/lib64",
           *cmd))

def context(m):
    vals = [m.get(k) for k in ("max_model_len","context_length","max_context_length")]
    vals += [(m.get("meta") or {}).get("n_ctx"),(m.get("limit") or {}).get("context")]
    return max([v for v in vals if isinstance(v,int)] or [0])

def ready(profile, d, expected):
    end = time.monotonic()+300
    while time.monotonic()<end:
        sample(d)
        try:
            r=run(ct(251,"curl","-fsS","--max-time","5",BASE+"/models"),timeout=10)
            models=json.loads(r.stdout)
            put(d/"models.json",models)
            for m in models["data"]:
                mid=m["id"]
                if not expected(mid): continue
                status=m.get("status",{})
                if isinstance(status,dict) and status.get("value") not in (None,"loaded"): continue
                if profile=="B15-D":
                    health=run(ct(251,"curl","-fsS","--max-time","5",BASE.removesuffix("/v1")+"/health"),check=False)
                    if health.returncode: continue
                    hh=json.loads(health.stdout)
                    put(d/"health.json",hh)
                    if hh.get("loaded") is not True: continue
                n=context(m)
                if n != 65536:
                    pr=run(ct(251,"curl","-fsS","--max-time","5",BASE.removesuffix("/v1")+"/props"),
                           timeout=10,check=False)
                    if pr.returncode==0:
                        props=json.loads(pr.stdout)
                        put(d/"props.json",props)
                        n=max(n,props.get("default_generation_settings",{}).get("n_ctx",0) or 0)
                if n == 65536:
                    log(f"{profile} READY id={mid} context={n}")
                    return mid
                raise RuntimeError(f"Model {mid} context not confirmed exactly65536: {n}")
        except (ValueError, KeyError, sp.TimeoutExpired):
            pass
        except RuntimeError as e:
            if str(e).startswith("Model "): raise
        time.sleep(3)
    raise TimeoutError("API readiness timeout or expected model absent")

LLAMA = {
"L12-B":"/root/skynet-lab/results/final-optimization-20261212T101922Z/L12-B/command.json",
"N12-E":"/root/skynet-lab/results/gptoss-partial-20261212T115438Z/N12-E/command.json",
"L10-B":"/root/skynet-lab/results/night-optimization-20261211T214322Z/L10-B/command.json"}
PACK="/mnt/modelos/basalt/dflash2-experiments/basalt-final-20261212T104324Z/Qwen4-35B-A3B-UD-Q4_K_XL-v3-DFlash2.basalt"

def start(profile,d):
    idle()
    if profile in ("N11-T","S11"):
        args=["--preset","N11" if profile=="N11-T" else "S11","--context","64k","--parallel","1",
              "--vision","off","--drafting","dflash2" if profile=="N11-T" else "mtp","--loop","off",
              "--port",str(PORT),"--effort","low",
              "--tune","skip","--access","lan","--no-api-key","--no-tui","--yes"]
        if profile=="S11": args += ["--mtp","on"]
        put(d/"command.json",STRATA+args)
        if watched(strata(*args),d,"launch.log",300):
            raise RuntimeError("Strata launch failed")
        expected=lambda x:x==("qwen3.8-flash-next-iq3_xxs" if profile=="N11-T" else "qwen4-35b-a3b-gsq-rco-iq3_xxs")
    elif profile=="B15-D":
        config={"version":2,"models":[{"model":PACK,"gpu":"0",
                "max-context":65536,"kv":"int8"}],
                "engine":{"expert-profile":"/opt/basalt-ada/data/profiles/qwen4exp-40x256.prof",
                "resident-experts":True,"pool-workers":4,"ram-reserve-mib":6144,
                "prefill-cpu-share":0.6,"spec":8,"ple-io":"ram",
                "vram-reserve-mib":1024,"drafter":"dflash2"},
                "server":{"host":"0.0.0.0","port":PORT}}
        put(d/"basalt.json",config)
        cfg="/root/skynet-lab/research-B15-D-"+STAMP+"-"+str(PORT)+".json"
        run(ct(250,"tee",cfg),data=json.dumps(config))
        server(profile,["/opt/basalt-ada/bin/basalt","serve","--config",cfg,
                        "--max-running","1","--health-loading","503"],
               d,"/opt/basalt-ada")
        expected=lambda x:x=="Qwen4-35B-A3B UD-Q4_K_XL MTP vision"
    elif profile in LLAMA:
        cmd=json.loads(cat(250,LLAMA[profile]))
        put(d/"original-command.json",cmd)
        for flag,value in (("--host","0.0.0.0"),("-c","65536"),("--reasoning-budget","-1"),("--port",str(PORT))):
            cmd[cmd.index(flag)+1]=value
        server(profile,cmd,d)
        expected=lambda x:x==profile
    elif profile=="C10":
        (d/"service.txt").write_text(run(ct(250,"systemctl","cat",GEMMA)).stdout)
        raw=run(ct(250,"systemctl","show",GEMMA,"-p","ExecStart","--value")).stdout
        # systemd renders argv[] as a shell-like string for this known service.
        cmd=shlex.split(raw.split("argv[]=",1)[1].split(" ; ",1)[0])
        if "--port" not in cmd: raise RuntimeError("Gemma port flag missing")
        cmd[cmd.index("--port")+1]=str(PORT)
        server(profile,cmd,d)
        expected=lambda x:"gemma-4-26b-a4b" in x.lower()
    else:
        raise ValueError(profile)
    return ready(profile,d,expected)

def pull(remote,local):
    r=run(ct(251,"cat",remote),timeout=30,check=False)
    if r.returncode or not r.stdout.strip():
        log("Artifact missing: "+remote)
        return False
    P(local).write_text(r.stdout)
    return True

def record(p,res):
    put(p/"result.json",res)
    with (ROOT/"summary.jsonl").open("a") as f: f.write(json.dumps(res)+"\n")
    log(json.dumps(res,ensure_ascii=False))

def case(profile,mid,caseid,prompt,p,res):
    remote=REMOTE+"/"+profile+"/"+caseid
    run(ct(251,"mkdir","-p",remote))
    for k,v in (("model.base_url",BASE),("model.default",mid)):
        run(ct(251,H,"-p","research","config","set",k,v))
    args=ct(251,"timeout","--kill-after=10s","1200",H,"-p","research",
            "--provider","custom","-m",mid,"--reasoning","low","--ignore-rules",
            "-t","file","--usage-file",remote+"/usage.json","-z",prompt)
    t=time.monotonic()
    try:
        res["rc"]=watched(args,p,"answer.log",1240)
    except TimeoutError:
        res["rc"]=124
    finally:
        res["wall_s"]=round(time.monotonic()-t,3)
        put(p/"result.json",res)
    res["status"]="TIMEOUT" if res["rc"] in (124,137) else "INCOMPLETE"
    if not pull(remote+"/usage.json",p/"usage.json"):
        res["artifact_error"]="missing usage"
        return
    try:
        u=json.loads((p/"usage.json").read_text())
        res.update({k:u.get(k) for k in ("completed","failed","partial","interrupted","api_calls","input_tokens",
                    "output_tokens","reasoning_tokens","cache_read_tokens","turn_exit_reason","auxiliary","session_id")})
        sid=u.get("session_id")
        if not sid: raise ValueError("missing session id")
        x=run(ct(251,H,"-p","research","sessions","export","--session-id",sid,
                 "--format","jsonl","--redact",remote+"/session.jsonl"),timeout=90,check=False)
        (p/"export.log").write_text(x.stdout+x.stderr)
        if x.returncode or not pull(remote+"/session.jsonl",p/"session.jsonl"):
            raise ValueError("session export missing")
        s=json.loads((p/"session.jsonl").read_text())
        route=json.loads(s["model_config"])["gateway_runtime"]
        tools=json.loads(s["tool_names"])["tools"]
        names=sorted(x["function"]["name"] for x in tools)
        res.update(tool_calls=s.get("tool_call_count"),route=route,tools=names)
        res["route_ok"]=(route.get("base_url","").rstrip("/")==BASE and
            route.get("model")==mid and route.get("fallback_active") is False and
            names==["patch","read_file","search_files","write_file"])
        if not res["route_ok"]: raise RuntimeError("route/tool verification failed")
        calls=[c for m in s.get("messages",[]) for c in (m.get("tool_calls") or [])]
        res["actual_calls"]=[c.get("function",{}).get("name") for c in calls]
        if any(n not in ("search_files","read_file") for n in res["actual_calls"]):
            raise RuntimeError("Unexpected write or non-documentary tool call")
        if res["rc"]==0 and u.get("completed") is True and not u.get("failed") and not u.get("interrupted") and (p/"answer.log").stat().st_size:
            res["status"]="COMPLETE"
    except (ValueError,KeyError,TypeError) as e:
        res["artifact_error"]=repr(e)

def logs(profile,d,since):
    if profile in ("N11-T","S11"):
        r=run(ct(250,"cat","/root/.local/state/strata/launch/"+("n11" if profile=="N11-T" else "s11")+".engine.log"),check=False)
    else:
        unit=UNIT+"-"+str(PORT)+"-"+profile.lower()+".service"
        r=run(ct(250,"journalctl","-u",unit,"--since",since,"--no-pager"),timeout=60,check=False)
    (d/"engine.log").write_text(r.stdout+r.stderr)


LAB="/opt/skynet-library-lab-v1"
VERIFY=r"""import hashlib,json,sys
from pathlib import Path
p=Path(sys.argv[1])
m=json.loads((p/'manifest.json').read_text())
assert len(m)==44 and len({r['text'] for r in m})==44
assert {x.name for x in p.glob('*.txt')}=={r['text'] for r in m}
for r in m:
    f=p/r['text']
    assert f.parent==p and f.is_file()
    with f.open('rb') as fd:
        assert hashlib.file_digest(fd,'sha256').hexdigest()==r['text_sha256'],f
    assert f.stat().st_size==r['bytes'],f
    with f.open(encoding='utf-8') as fd:
        marks=sum(line.startswith('===== PDF PAGE INDEX ') for line in fd)
    assert marks==r['pages'],(f,marks,r['pages'])
print(json.dumps({'documents':len(m),'pages':sum(r['pages'] for r in m),'empty_pages':sum(r['empty_pages'] for r in m),'bytes':sum(r['bytes'] for r in m)},ensure_ascii=False))
"""
BUILD=r"""import hashlib,json,sys,time
from pathlib import Path
from pypdf import PdfReader
src=Path('/opt/haystack/library')
dst=Path(sys.argv[1])
dst.mkdir(mode=0o700,exist_ok=False)
files=sorted(src.rglob('*.pdf'))
assert len(files)==44 and len({p.stem for p in files})==44
def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
m=[]
for n,p in enumerate(files,1):
    t=time.monotonic()
    pdf=PdfReader(p)
    out=dst/(p.stem+'.txt')
    empty=0
    with out.open('w',encoding='utf-8') as f:
        for i,page in enumerate(pdf.pages):
            text=page.extract_text() or ''
            empty+=not text.strip()
            f.write(f'\n===== PDF PAGE INDEX {i} =====\n'+text+'\n')
    m.append(dict(pdf=p.name,pdf_sha256=sha(p),text=out.name,text_sha256=sha(out),pages=len(pdf.pages),empty_pages=empty,bytes=out.stat().st_size))
    print(f'{n}/44 {p.name} pages={len(pdf.pages)} empty={empty} seconds={time.monotonic()-t:.2f}',flush=True)
(dst/'manifest.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
"""

def library():
    if run(ct(251,"test","-d",LAB),check=False).returncode==0:
        log("Using existing CT251 library; verify without reconversion")
    else:
        if run(ct(255,"test","-d",LAB),check=False).returncode:
            stage=LAB+".stage-"+STAMP
            p=sp.run(ct(255,"/opt/haystack/venv/bin/python","-u","-c",BUILD,stage),timeout=7200)
            if p.returncode: raise RuntimeError("Library conversion failed; staging preserved")
            run(ct(255,"/opt/haystack/venv/bin/python","-c",VERIFY,stage),timeout=120)
            run(ct(255,"mv","-T",stage,LAB))
        run(ct(255,"/opt/haystack/venv/bin/python","-c",VERIFY,LAB),timeout=120)
        arc="/var/tmp/skynet-k05-"+STAMP+".tar.gz"
        stage=LAB+".stage-"+STAMP
        run(ct(255,"tar","-C",LAB,"-czf",arc,"."),timeout=300)
        with tempfile.TemporaryDirectory() as tmp:
            local=str(P(tmp)/"library.tar.gz")
            run(["pct","pull","255",arc,local],timeout=300)
            run(["pct","push","251",local,arc],timeout=300)
        run(ct(251,"mkdir","-m","700",stage))
        run(ct(251,"tar","-C",stage,"-xzf",arc),timeout=300)
        run(ct(251,"python3","-c",VERIFY,stage),timeout=120)
        run(ct(251,"mv","-T",stage,LAB))
    v=json.loads(run(ct(251,"python3","-c",VERIFY,LAB),timeout=120).stdout)
    put(ROOT/"library.json",v)
    log("LIBRARY "+json.dumps(v))
    if v["pages"]!=42273:
        raise RuntimeError("Library page count differs from historical inventory; inspect before comparison")
    manifest=json.loads(cat(251,LAB+"/manifest.json"))
    put(ROOT/"manifest.json",manifest)
    if any(r["pdf"].startswith("postgresql_13") for r in manifest):
        raise RuntimeError("Negative version case no longer valid")

def main():
    global CURRENT, LOW, PORT, BASE, ORIGINAL
    log("ROOT="+str(ROOT))
    library()
    common=(" Responde en español, usando exclusivamente la biblioteca documental local "+LAB+
            ". Usa search_files y read_file; no escribas ni modifiques archivos, no leas otros directorios, "
            "no uses Internet ni terminal. Identifica archivo, edición/versión y páginas o índices PDF "
            "cuando puedas verificarlos. No inventes datos ni citas; indica expresamente los límites de la evidencia.")
    questions={
        "L01-EXACT":"En Oracle Database 19c, indica la causa y acción oficiales del error ORA-01552. Conserva todas las condiciones de la documentación.",
        "L02-CONCEPT":"En PostgreSQL 18.7, ¿cómo consigue la base de datos que lectores y escritores trabajen concurrentemente sin ver cambios no confirmados? Explica el mecanismo, sus límites y qué ocurre con las versiones antiguas de las filas.",
        "L03-COMPARE":"En PostgreSQL 18.7, compara VACUUM normal y VACUUM FULL en reutilización y devolución de espacio al sistema operativo, espacio adicional y bloqueo/concurrencia. Indica excepciones documentadas.",
        "L04-DIAG":"En Oracle 19c aparece ORA-01552 al intentar utilizar el segmento rollback SYSTEM para SYSAUDIT. Explica posibles causas y propone consultas SQL solo lectura para comprobar la configuración UNDO, los segmentos y su estado. Verifica las vistas y columnas en documentación oficial local; distingue hipótesis de hechos, no propongas modificaciones ni ejecutes SQL.",
        "L05-NEGATIVE":"Localiza la causa y acción oficiales de ORA-99999 en Oracle Database 19c. Si no consta en los manuales disponibles, dilo y no lo sustituyas por otro error.",
        "L06-VERSION":"En PostgreSQL 13, ¿qué columnas tiene pg_stat_activity? Verifica exclusivamente documentación de esa versión; si no está disponible, indícalo y no sustituyas por otra versión."
    }
    prompts={k:q+common for k,q in questions.items()}
    put(ROOT/"prompts.json",prompts)
    ORIGINAL=cat(251,"/root/.hermes/profiles/research/config.yaml")
    (ROOT/"research-config.before.yaml").write_text(ORIGINAL)
    setup="""from pathlib import Path
import yaml
p=Path('/root/.hermes/profiles/research/config.yaml')
d=yaml.safe_load(p.read_text()) or {}
d['mcp_servers']={}
p.write_text(yaml.safe_dump(d,sort_keys=False,allow_unicode=True))
"""
    run(ct(251,"/root/.hermes/installs/8a4017c4cabfe15f/environments/eb6de8d117064886b83d4e0383aee102/venv/bin/python3.14","-c",setup))
    for k,v in (("tools.tool_search.enabled","off"),("agent.max_turns","12"),("agent.budget_warning_ratio","0.75"),("agent.run_budget_seconds","900"),("agent.api_max_retries","1"),("agent.auto_recovery_cycles","0")):
        run(ct(251,H,"-p","research","config","set",k,v))
    idle()
    profile="B15-D"
    PORT=8134
    BASE=f"http://192.168.0.164:{PORT}/v1"
    engine=ROOT/profile/"engine"
    engine.mkdir(parents=True)
    since=run(ct(250,"date","+%Y-%m-%d %H:%M:%S")).stdout.strip()
    CURRENT=profile
    t=time.monotonic()
    mid=start(profile,engine)
    log("SINGLE MODEL LOAD "+str(round(time.monotonic()-t,3)))
    for k,prompt in prompts.items():
        p=ROOT/profile/k
        p.mkdir()
        (p/"prompt.txt").write_text(prompt)
        LOW=0
        res={"profile":profile,"case":k,"port":PORT,"status":"RUN_ERROR","model":mid}
        log("START "+k)
        fatal=False
        try:
            case(profile,mid,k,prompt,p,res)
        except Exception as e:
            res["error"]=repr(e)
            fatal=isinstance(e,MemoryError) or "route/tool verification" in str(e) or "Unexpected write" in str(e)
        finally:
            record(p,res)
        if fatal: raise RuntimeError("Safety/route guard stopped batch")
    stop(profile)
    CURRENT=None
    run(ct(251,"python3","-c",VERIFY,LAB),timeout=120)
    logs(profile,engine,since)
    (ROOT/"COMPLETE").write_text(dt.datetime.now(dt.timezone.utc).isoformat()+"\n")
    for k in prompts:
        p=ROOT/profile/k
        print("\n========== "+k+" ==========",flush=True)
        print((p/"answer.log").read_text() if (p/"answer.log").exists() else "NO ANSWER",flush=True)
        if (p/"session.jsonl").exists():
            sess=json.loads((p/"session.jsonl").read_text())
            for m in sess.get("messages",[]):
                for call in m.get("tool_calls") or []:
                    f=call.get("function",{})
                    print("CALL",f.get("name"),f.get("arguments"),flush=True)
                if m.get("role")=="tool":
                    c=str(m.get("content") or "")
                    print("RESULT_CHARS",len(c),"PREVIEW",c[:300],flush=True)


def interrupt(signum,frame):
    raise KeyboardInterrupt("signal "+str(signum))

signal.signal(signal.SIGTERM,interrupt)
try:
    main()
finally:
    if CURRENT:
        try: stop(CURRENT)
        except Exception as e: log("Cleanup: "+repr(e))
    if ORIGINAL is not None:
        try:
            run(ct(251,"tee","/root/.hermes/profiles/research/config.yaml"),data=ORIGINAL)
        except Exception as e: log("Profile restore: "+repr(e))
