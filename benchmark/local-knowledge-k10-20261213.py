#!/usr/bin/env python3
"""K10 four-manual QMD acceptance, six original cases, frozen B15-D."""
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
            "-t","file,qmdpilot","--usage-file",remote+"/usage.json","-z",prompt)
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
            set(names)=={"patch","read_file","search_files","write_file",
                         "mcp__qmdpilot__query","mcp__qmdpilot__get",
                         "mcp__qmdpilot__multi_get","mcp__qmdpilot__status",
                         "mcp__qmdpilot__metadata","mcp__qmdpilot__list_resources",
                         "mcp__qmdpilot__read_resource"})
        if not res["route_ok"]: raise RuntimeError("route/tool verification failed")
        calls=[c for m in s.get("messages",[]) for c in (m.get("tool_calls") or [])]
        res["actual_calls"]=[c.get("function",{}).get("name") for c in calls]
        if any(n not in ("search_files","read_file") and not (isinstance(n,str) and n.startswith("mcp__qmdpilot__")) for n in res["actual_calls"]):
            raise RuntimeError("Unexpected write or non-documentary tool call")
        if res["rc"]==0 and u.get("completed") is True and not u.get("failed") and not u.get("interrupted") and (p/"answer.log").stat().st_size:
            res["status"]="COMPLETE"
            res["qmd_used"]=any(n.endswith("_query") and n.startswith("mcp__qmdpilot__") for n in res["actual_calls"] if isinstance(n,str))
    except (ValueError,KeyError,TypeError) as e:
        res["artifact_error"]=repr(e)

def logs(profile,d,since):
    if profile in ("N11-T","S11"):
        r=run(ct(250,"cat","/root/.local/state/strata/launch/"+("n11" if profile=="N11-T" else "s11")+".engine.log"),check=False)
    else:
        unit=UNIT+"-"+str(PORT)+"-"+profile.lower()+".service"
        r=run(ct(250,"journalctl","-u",unit,"--since",since,"--no-pager"),timeout=60,check=False)
    (d/"engine.log").write_text(r.stdout+r.stderr)


LAB="/opt/skynet-qmd-lab-v1"
PILOT=LAB+"/k09-four-manuals"
NODE=LAB+"/runtime/node-v24.24.0-linux-x64/bin/node"
QMD=LAB+"/app/node_modules/.bin/qmd"
PY="/root/.hermes/installs/8a4017c4cabfe15f/environments/eb6de8d117064886b83d4e0383aee102/venv/bin/python3.14"
MCP_ENV={
    "PATH":LAB+"/runtime/node-v24.24.0-linux-x64/bin:/root/.local/bin:/usr/local/bin:/usr/bin:/bin",
    "XDG_CONFIG_HOME":PILOT+"/config",
    "XDG_CACHE_HOME":PILOT+"/cache",
    "QMD_CONFIG_DIR":PILOT+"/config/qmd",
    "QMD_FORCE_CPU":"1"
}
def pilot():
    cmd=ct(251,"env",*[k+"="+v for k,v in MCP_ENV.items()],NODE,QMD,"status")
    status=run(cmd,timeout=30).stdout
    (ROOT/"qmd-status.txt").write_text(status)
    if "10693 embedded" not in status.replace(",","") or "171 files indexed" not in status or "Pending:" in status:
        raise RuntimeError("Unexpected QMD pilot coverage: "+status)
    log("QMD K09: 171 blocks, 10693 vectors, no pending")
    info=json.loads(run(ct(251,"curl","-fsS","--max-time","5","http://192.168.0.171:6381/info")).stdout)
    assert info["model_dtype"]=="float32" and info["model_id"]=="/opt/tei/models/bge-m3",info
    # Native MCP protocol preflight, without the model or any custom search adapter.
    probe=r"""import asyncio,json,sys
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
async def main():
    c=json.loads(sys.argv[1])
    async with stdio_client(StdioServerParameters(command=c["command"],args=c["args"],env=c["env"])) as (r,w):
        async with ClientSession(r,w) as s:
            await s.initialize()
            t=await s.list_tools()
            names=sorted(x.name for x in t.tools)
            print("MCP TOOLS",names,flush=True)
            assert names==["get","metadata","multi_get","query","status"],names
            q=await s.call_tool("query",{"searches":[{"type":"lex","query":"VACUUM FULL"}],"collections":["pg18-pages"],"rerank":False,"limit":2})
            # MCP SDK versions differ in Python attribute naming; inspect the
            # serialized protocol payload, not a particular SDK's attributes.
            def payload(result):
                obj=result.model_dump(mode="json",by_alias=True)
                err=obj.get("isError",obj.get("is_error"))
                assert err is False, obj
                return obj
            qdata=payload(q)
            print("QUERY",json.dumps(qdata,ensure_ascii=False),flush=True)
            structured=qdata.get("structuredContent") or qdata.get("structured_content")
            assert isinstance(structured,dict) and structured.get("results"),qdata
            d=structured["results"][0]
            g=await s.call_tool("get",{"file":d["docid"],"fromLine":max(1,d["line"]-5),"maxLines":25,"lineNumbers":True})
            gdata=payload(g)
            assert gdata.get("content"),gdata
            print("GET",json.dumps(gdata,ensure_ascii=False),flush=True)
asyncio.run(main())
"""
    server={"command":NODE,"args":[QMD,"mcp"],"env":MCP_ENV,"timeout":45,"connect_timeout":45}
    p=run(ct(251,PY,"-c",probe,json.dumps(server)),timeout=100,check=False)
    (ROOT/"mcp-preflight.log").write_text(p.stdout+p.stderr)
    print(p.stdout+p.stderr,flush=True)
    if p.returncode: raise RuntimeError("Native QMD MCP preflight failed; no model loaded")
    return server

def main():
    global CURRENT, LOW, PORT, BASE, ORIGINAL
    log("ROOT="+str(ROOT))
    server_cfg=pilot()
    common=(" Responde en español, usando exclusivamente la documentación local disponible en QMD. "
            "Utiliza la herramienta MCP QMD para localizar documentación y leer pasajes; puedes también usar las herramientas "
            "nativas search_files y read_file dentro de "+LAB+"/pages-v1. "
            "En QMD usa búsquedas tipadas (searches), rerank=false y resultados acotados; "
            "no uses expansión automática ni modelos auxiliares en esta prueba. "
            "No escribas ni modifiques archivos, no leas otros directorios, no uses Internet ni terminal. "
            "Identifica archivo, edición/versión y páginas o índices PDF cuando puedas verificarlos. "
            "No inventes datos ni citas; indica expresamente los límites de la evidencia.")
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
import sys,json,yaml
p=Path('/root/.hermes/profiles/research/config.yaml')
d=yaml.safe_load(p.read_text()) or {}
d['mcp_servers']={'qmdpilot':json.loads(sys.argv[1])}
p.write_text(yaml.safe_dump(d,sort_keys=False,allow_unicode=True))
"""
    run(ct(251,PY,"-c",setup,json.dumps(server_cfg)))
    t=run(ct(251,H,"-p","research","mcp","test","qmdpilot"),timeout=90,check=False)
    (ROOT/"hermes-mcp-test.log").write_text(t.stdout+t.stderr)
    print(t.stdout+t.stderr,flush=True)
    if t.returncode: raise RuntimeError("Hermes MCP connection test failed")
    # CLI startup passes raw -t names to discover_mcp_tools (literal server
    # name filter). Verify that exact path before spending GPU time.
    discover=r"""import json
from hermes_cli.mcp_startup import set_mcp_server_filter
from tools.mcp.manager import discover_mcp_tools, get_registered_mcp_server_names
names=set_mcp_server_filter("file,qmdpilot")
assert names==["file","qmdpilot"],names
tools=discover_mcp_tools(allowed_mcp_names=names)
print("REGISTERED MCP TOOLS",json.dumps(tools),flush=True)
assert "qmdpilot" in get_registered_mcp_server_names(),get_registered_mcp_server_names()
assert set(tools)=={"mcp__qmdpilot__query","mcp__qmdpilot__get","mcp__qmdpilot__multi_get","mcp__qmdpilot__status","mcp__qmdpilot__metadata","mcp__qmdpilot__list_resources","mcp__qmdpilot__read_resource"},tools
"""
    pre=run(ct(251,"env","HERMES_HOME=/root/.hermes/profiles/research",PY,"-c",discover),timeout=90,check=False)
    (ROOT/"hermes-mcp-discovery.log").write_text(pre.stdout+pre.stderr)
    print(pre.stdout+pre.stderr,flush=True)
    if pre.returncode: raise RuntimeError("Hermes filtered discovery failed; no model loaded")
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
            print("\n========== "+k+" ==========",flush=True)
            print((p/"answer.log").read_text() if (p/"answer.log").exists() else "NO ANSWER",flush=True)
        if fatal: raise RuntimeError("Safety/route guard stopped batch")
    stop(profile)
    CURRENT=None
    logs(profile,engine,since)
    (ROOT/"COMPLETE").write_text(dt.datetime.now(dt.timezone.utc).isoformat()+"\n")
    print("ALL ANSWERS, USAGE AND FULL TRACES SAVED IN",ROOT,flush=True)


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
