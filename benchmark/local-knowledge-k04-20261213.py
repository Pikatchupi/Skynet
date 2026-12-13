#!/usr/bin/env python3
"""K04: native MCP plus file recovery; inspect archived K03 spill before inference."""
import datetime as dt
import json
import os
import pathlib
import shlex
import signal
import subprocess as sp
import time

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
            "-t","file,mcp-skynet-knowledge","--usage-file",remote+"/usage.json","-z",prompt)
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
            (names==["mcp__skynet_knowledge__search_knowledge","patch","read_file","search_files","write_file"]))
        if not res["route_ok"]: raise RuntimeError("route/tool verification failed")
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


def main():
    global CURRENT, LOW, PORT, BASE, ORIGINAL
    question = ("En Oracle Database 19c, explica qué significan USN, RSSIZE, XACTS y WRITES "
                "de V$ROLLSTAT, con sus tipos de datos y unidades si están documentadas. "
                "Cita el archivo o documento y las páginas originales. "
                "Usa exclusivamente la documentación local, no Internet ni terminal. "
                "Si no puedes verificar algún dato, indícalo.")
    # Reuse the first K03 archived reply; do not make a new retrieval for this control.
    preflight = r"""import json
from pathlib import Path
from tools.file_tools import read_file_tool
p=Path('/root/.hermes/profiles/research/cache/spillover/call_9596545622594fb886ce51de.txt')
if not p.is_file():
    print('ARCHIVE MISSING')
    raise SystemExit(2)
raw=p.read_text()
lines=raw.splitlines()
anchors=['USN NUMBER Rollback segment number','RSSIZE NUMBER Size (in bytes)','XACTS NUMBER Number of active transactions','WRITES NUMBER Number of bytes written']
print('RAW_CHARS',len(raw),'LINES',len(lines),'MAX_LINE',max(map(len,lines),default=0))
for a in anchors:
    print('RAW',a,a in raw)
print('REFERENCE_19C', 'oracle-db_19c_reference_E96196-45.pdf' in raw)
line=next((i for i,l in enumerate(lines,1) if 'V$ROLLSTAT contains rollback segment statistics' in l),1)
print('DEFINITION_LINE',line)
r=json.loads(read_file_tool(path=str(p),offset=max(1,line-3),limit=100))
content=r.get('content','')
print('READ_META',json.dumps({k:v for k,v in r.items() if k!='content'},ensure_ascii=False))
print('READ_CHARS',len(content))
for a in anchors:
    print('NATIVE_READ',a,a in content)
print('PREVIEW',content[:1600])
if not all(a in content for a in anchors):
    print('K04 PREFLIGHT FAIL: native file read did not expose all four definitions; no inference')
    raise SystemExit(3)
print('K04 PREFLIGHT PASS')
"""
    check=run(ct(251,"env","HERMES_HOME=/root/.hermes/profiles/research",
        "/root/.hermes/installs/8a4017c4cabfe15f/environments/eb6de8d117064886b83d4e0383aee102/venv/bin/python3.14",
        "-c",preflight),timeout=60,check=False)
    (ROOT/"archive-preflight.log").write_text(check.stdout+check.stderr)
    print(check.stdout+check.stderr,flush=True)
    if check.returncode:
        log("K04 preflight stopped before inference; root="+str(ROOT))
        return
    prompts = {"K04-MCP-FILE": question +
        " Usa search_knowledge con Oracle 19c. Si devuelve un archivo spillover, usa read_file "
        "y search_files solo sobre el archivo de resultado indicado por la herramienta antes de "
        "repetir una consulta. Mantén la versión 19c. No uses write_file ni patch ni leas "
        "otros directorios."}
    put(ROOT/"prompts.json",prompts)
    ORIGINAL=cat(251,"/root/.hermes/profiles/research/config.yaml")
    (ROOT/"research-config.before.yaml").write_text(ORIGINAL)
    # Reuse the already tested single-tool configuration, temporarily scoped to research.
    setup = """from pathlib import Path
import yaml
base = Path('/root/.hermes/config.yaml')
target = Path('/root/.hermes/profiles/research/config.yaml')
src = yaml.safe_load(base.read_text()) or {}
dst = yaml.safe_load(target.read_text()) or {}
server = src['mcp_servers']['skynet-knowledge']
assert server.get('url') == 'http://192.168.0.170:1417/mcp/', 'Unexpected MCP endpoint'
dst['mcp_servers'] = {'skynet-knowledge': server}
target.write_text(yaml.safe_dump(dst, sort_keys=False, allow_unicode=True))
"""
    run(ct(251,"/root/.hermes/installs/8a4017c4cabfe15f/environments/eb6de8d117064886b83d4e0383aee102/venv/bin/python3.14","-c",setup))
    run(ct(251,H,"-p","research","config","set","tools.tool_search.enabled","off"))
    for k,v in (("agent.max_turns","12"),("agent.budget_warning_ratio","0.75"),("agent.run_budget_seconds","900"),("agent.api_max_retries","1"),("agent.auto_recovery_cycles","0")):
        run(ct(251,H,"-p","research","config","set",k,v))
    log("ROOT="+str(ROOT))
    idle()
    profiles=("B15-D",)
    for i,profile in enumerate(profiles):
        for j,k in enumerate(("K04-MCP-FILE",)):
            PORT=8134+i*3+j
            BASE=f"http://192.168.0.164:{PORT}/v1"
            p=ROOT/profile/k
            p.mkdir(parents=True)
            (p/"prompt.txt").write_text(prompts[k])
            LOW=0
            since=run(ct(250,"date","+%Y-%m-%d %H:%M:%S")).stdout.strip()
            res={"profile":profile,"case":k,"port":PORT,"status":"START_ERROR"}
            CURRENT=profile
            fatal=False
            log(f"START {profile} {k} port={PORT}")
            try:
                t=time.monotonic()
                mid=start(profile,p)
                res["load_s"]=round(time.monotonic()-t,3)
                res["model"]=mid
                res["status"]="RUN_ERROR"
                case(profile,mid,k,prompts[k],p,res)
            except Exception as e:
                res["error"]=repr(e)
                fatal=isinstance(e,MemoryError) or "route/tool verification" in str(e)
            finally:
                # Close endpoint permanently before collecting logs or moving on.
                try:
                    stop(profile)
                finally:
                    try:
                        logs(profile,p,since)
                        if profile=="B15-D":
                            cfg=json.loads((p/"basalt.json").read_text())
                            r=run(ct(250,"bash","-lc","find /root/.cache/basalt -name engine.log -printf '%T@ %p\\n' | sort -nr | head -1"),check=False)
                            if r.stdout.strip():
                                f=r.stdout.strip().split(" ",1)[1]
                                (p/"basalt-engine.log").write_text(cat(250,f))
                    except Exception as e: res["log_error"]=repr(e)
                    record(p,res)
                CURRENT=None
            if fatal: raise RuntimeError("Safety/route guard stopped batch")
    (ROOT/"COMPLETE").write_text(dt.datetime.now(dt.timezone.utc).isoformat()+"\n")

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
