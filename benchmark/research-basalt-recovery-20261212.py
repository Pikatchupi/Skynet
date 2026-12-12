#!/usr/bin/env python3
"""Skynet research comparison, run on Proxmox host, not inside CT."""
import datetime as dt
import json
import os
import pathlib
import shlex
import signal
import subprocess as sp
import time

P = pathlib.Path
STAMP = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
ROOT = P("/root/skynet-research-batch") / STAMP
ROOT.mkdir(parents=True, exist_ok=False)
REMOTE = "/root/skynet-research/batch-" + STAMP
BASE = "http://192.168.0.164:8080/v1"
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
        ss = run(ct(250,"ss","-H","-ltn","sport = :8080")).stdout.strip()
        gpu = run(ct(250,"/usr/local/bin/nvidia-smi",
                     "--query-compute-apps=pid,used_gpu_memory",
                     "--format=csv,noheader,nounits")).stdout.strip()
        if not ss and not gpu:
            return
        time.sleep(2)
    raise RuntimeError("Port8080 or GPU still occupied; not killing unknown processes")

def strata(*args):
    return ct(250,"env","PATH="+ENVPATH,*STRATA,*args)

def stop(profile):
    if profile == "B15-D":
        run(ct(250,"systemctl","stop","skynet-basalt-research-recovery.service"),timeout=90)
    elif profile == "N11-T":
        run(strata("--stop","--preset","N11"),timeout=90,check=False)
    elif profile == "C10":
        run(ct(250,"systemctl","stop",GEMMA),timeout=90)
    else:
        run(ct(250,"systemctl","stop",UNIT+"-"+profile.lower()+".service"),
            timeout=90,check=False)
    idle()

def server(profile, cmd, d, cwd="/root"):
    put(d/"command.json",cmd)
    unit = UNIT+"-"+profile.lower()
    run(ct(250,"systemd-run","--unit="+unit,"--collect",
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
                n=context(m)
                if n < 64000:
                    pr=run(ct(251,"curl","-fsS","--max-time","5",BASE.removesuffix("/v1")+"/props"),
                           timeout=10,check=False)
                    if pr.returncode==0:
                        props=json.loads(pr.stdout)
                        put(d/"props.json",props)
                        n=max(n,props.get("default_generation_settings",{}).get("n_ctx",0) or 0)
                if n >= 64000:
                    log(f"{profile} READY id={mid} context={n}")
                    return mid
                raise RuntimeError(f"Model {mid} context not confirmed >=64000: {n}")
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
    if profile=="N11-T":
        args=["--preset","N11","--context","64k","--parallel","1",
              "--vision","off","--drafting","dflash2","--loop","off",
              "--tune","skip","--access","lan","--no-api-key","--no-tui","--yes"]
        put(d/"command.json",STRATA+args)
        if watched(strata(*args),d,"launch.log",300):
            raise RuntimeError("Strata launch failed")
        expected=lambda x:x=="qwen3.8-flash-next-iq3_xxs"
    elif profile=="B15-D":
        config={"version":2,"models":[{"model":PACK,"gpu":"0",
                "max-context":65536,"kv":"int8"}],
                "engine":{"expert-profile":"/opt/basalt-ada/data/profiles/qwen4exp-40x256.prof",
                "resident-experts":True,"pool-workers":4,"ram-reserve-mib":6144,
                "prefill-cpu-share":0.6,"spec":8,"ple-io":"ram",
                "vram-reserve-mib":1024,"drafter":"dflash2"},
                "server":{"host":"0.0.0.0","port":8080}}
        put(d/"basalt.json",config)
        cfg="/root/skynet-lab/research-B15-D-"+STAMP+".json"
        run(ct(250,"tee",cfg),data=json.dumps(config))
        server(profile,["/opt/basalt-ada/bin/basalt","serve","--config",cfg,
                        "--alias",profile,"--max-running","1","--health-loading","503"],
               d,"/opt/basalt-ada")
        expected=lambda x:x==profile
    elif profile in LLAMA:
        cmd=json.loads(cat(250,LLAMA[profile]))
        put(d/"original-command.json",cmd)
        for flag,value in (("--host","0.0.0.0"),("-c","65536"),("--reasoning-budget","-1")):
            cmd[cmd.index(flag)+1]=value
        server(profile,cmd,d)
        expected=lambda x:x==profile
    elif profile=="C10":
        (d/"service.txt").write_text(run(ct(250,"systemctl","cat",GEMMA)).stdout)
        run(ct(250,"systemctl","start",GEMMA),timeout=60)
        expected=lambda x:"gemma-4-26b-a4b" in x.lower()
    else:
        raise ValueError(profile)
    return ready(profile,d,expected)

def pull(remote,local):
    r=run(ct(251,"cat",remote),timeout=30,check=False)
    if r.returncode or not r.stdout.strip():
        log("Artifact missing or empty: "+remote)
        return False
    P(local).write_text(r.stdout)
    return True

def case(profile,mid,caseid,prompt,d):
    p=d/caseid
    p.mkdir()
    (p/"prompt.txt").write_text(prompt)
    remote=REMOTE+"/"+profile+"/"+caseid
    run(ct(251,"mkdir","-p",remote))
    lim=3600 if profile=="N12-E" else 600
    args=ct(251,"timeout","--kill-after=10s",str(lim),"/root/.local/bin/hermes","-p","research",
            "--provider","custom","-m",mid,"--reasoning","low","--ignore-rules",
            "-t","web","--usage-file",remote+"/usage.json","-z",prompt)
    t=time.monotonic()
    rc=watched(args,p,"answer.log",lim+40)
    res={"profile":profile,"case":caseid,"rc":rc,"wall_s":round(time.monotonic()-t,3)}
    if pull(remote+"/usage.json",p/"usage.json"):
        u=json.loads((p/"usage.json").read_text())
        res.update({k:u.get(k) for k in ("completed","failed","api_calls","input_tokens",
                    "output_tokens","reasoning_tokens","cache_read_tokens","turn_exit_reason")})
        sid=u.get("session_id")
        if sid:
            x=run(ct(251,"/root/.local/bin/hermes","-p","research","sessions","export","--session-id",sid,
                     "--format","jsonl","--redact",remote+"/session.jsonl"),timeout=90,check=False)
            (p/"export.log").write_text(x.stdout+x.stderr)
            if x.returncode==0 and pull(remote+"/session.jsonl",p/"session.jsonl"):
                s=json.loads((p/"session.jsonl").read_text())
                route=json.loads(s["model_config"])["gateway_runtime"]
                tools=json.loads(s["tool_names"])["tools"]
                names=sorted(x["function"]["name"] for x in tools)
                res.update(tool_calls=s.get("tool_call_count"),route=route,tools=names)
                res["route_ok"]=(route.get("base_url","").rstrip("/")==BASE and
                    route.get("model")==mid and route.get("fallback_active") is False and
                    names==["web_extract","web_search"] and
                    u.get("auxiliary",{}).get("api_calls")==0)
    if not (p/"usage.json").exists():
        res.update(completed=False, failed=True, artifact_missing=True)
    if rc in (124,137): res["timeout"]=True
    put(p/"result.json",res)
    with (ROOT/"summary.jsonl").open("a") as f: f.write(json.dumps(res)+"\n")
    log(json.dumps(res,ensure_ascii=False))
    if res.get("route_ok") is False:
        raise RuntimeError("Research route/tool verification failed; stop batch")

def logs(profile,d,since):
    if profile=="N11-T":
        r=run(ct(250,"cat","/root/.local/state/strata/launch/n11.engine.log"),check=False)
    else:
        unit=GEMMA if profile=="C10" else UNIT+"-"+profile.lower()+".service"
        r=run(ct(250,"journalctl","-u",unit,"--since",since,"--no-pager"),timeout=60,check=False)
    (d/"engine.log").write_text(r.stdout+r.stderr)

def main():
    global CURRENT, LOW
    prompts=json.loads(P("/root/skynet-research-batch/20261212T191811Z/prompts.json").read_text())
    put(ROOT/"prompts.json",prompts)
    log("ROOT="+str(ROOT))
    profile="B15-D"
    d=ROOT/profile
    d.mkdir()
    health=json.loads(run(ct(251,"curl","-fsS","--max-time","10",
        BASE.removesuffix("/v1")+"/health")).stdout)
    assert health.get("loaded") is True and health.get("max_context")==65536, health
    assert health.get("model")=="Qwen4-35B-A3B UD-Q4_K_XL MTP vision", health
    assert run(ct(250,"systemctl","is-active","skynet-basalt-research-recovery.service")).stdout.strip()=="active"
    CURRENT=profile
    put(d/"health.json",health)
    sample(d)
    mid=health["model"]
    run(ct(251,"/root/.local/bin/hermes","-p","research","config","set","model.default",mid))
    for k in ("G01","G02","G03"):
        try:
            case(profile,mid,k,prompts[k],d)
        except (ValueError, KeyError) as e:
            log(k+" ARTIFACT ERROR "+repr(e))
            put(d/k/"result.json",{"profile":profile,"case":k,"completed":False,"artifact_error":repr(e)})
    (d/"engine.log").write_text(cat(250,"/root/.cache/basalt/dda7d3e6791a4658/engine.log"))
    (d/"server.log").write_text(run(ct(250,"journalctl","-u","skynet-basalt-research-recovery","--no-pager"),timeout=60).stdout)
    stop(profile)
    CURRENT=None
    (ROOT/"COMPLETE").write_text(dt.datetime.now(dt.timezone.utc).isoformat()+"\n")
    log("COMPLETE "+str(ROOT))

def interrupt(signum,frame):
    raise KeyboardInterrupt("signal "+str(signum))

signal.signal(signal.SIGTERM,interrupt)
try:
    main()
finally:
    if CURRENT:
        try: stop(CURRENT)
        except Exception as e: log("Cleanup: "+repr(e))
    try:
        run(ct(251,"/root/.local/bin/hermes","-p","research","config","set","model.default",
               "qwen4-35b-a3b-gsq-rco-iq3_xxs"),timeout=30)
    except Exception as e: log("Profile restore: "+repr(e))
