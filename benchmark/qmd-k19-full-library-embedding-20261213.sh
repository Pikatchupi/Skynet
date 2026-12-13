#!/usr/bin/env bash
# Run from prxsky1. Temporary GPU ingestion on same QMD endpoint; restore CPU.
set -Eeuo pipefail
LAB=/opt/skynet-qmd-lab-v1
PILOT="$LAB/k18-library-20261213-193035"
DROP=/run/systemd/system/tei-gpu.service.d/99-skynet-k19.conf
test "$(pct exec 256 -- systemctl is-active tei-cpu.service)" = active
if pct exec 256 -- systemctl is-active --quiet tei-gpu.service; then
    echo "GPU TEI already active; refusing to alter existing job"; exit 1
fi
GPU=$(nvidia-smi --query-compute-apps=pid,used_gpu_memory --format=csv,noheader,nounits)
if [ -n "$GPU" ]; then
    echo "GPU busy: $GPU"; exit 1
fi
if pct exec 256 -- test -e "$DROP"; then
    echo "Existing override: $DROP"; exit 1
fi
# Reuse K18 verified index, never update/rebuild it here.
pct exec 251 -- bash -s <<'PREP'
set -Eeuo pipefail
LAB=/opt/skynet-qmd-lab-v1
PILOT="$LAB/k18-library-20261213-193035"
export PATH="$LAB/runtime/node-v24.24.0-linux-x64/bin:$PATH"
export XDG_CONFIG_HOME="$PILOT"
export XDG_CACHE_HOME="$PILOT/cache"
export QMD_CONFIG_DIR="$PILOT/config"
export INDEX_PATH="$PILOT/index.sqlite"
export QMD_FORCE_CPU=1
QMD="$LAB/app/node_modules/.bin/qmd"
cd "$PILOT"
python3 - "$PILOT" <<'PY'
import json,sqlite3,sys,shutil
from pathlib import Path
p=Path(sys.argv[1])
r=json.loads((p/"results/summary.json").read_text())
assert r["status"]=="PASS" and r["indexed_records"]==118805 and r["output"]==str(p)
assert not r["missing"] and not r["mismatches"] and not r["embeddings_generated"]
assert not (p/"results/k19-success.json").exists(), "Already completed"
assert shutil.disk_usage(p).free>=10*1024**3, "Need 10 GiB available"
with sqlite3.connect((p/"index.sqlite").as_uri()+"?mode=ro",uri=True) as db:
    counts=dict(db.execute("SELECT collection,count(*) FROM documents WHERE active=1 GROUP BY collection"))
    assert counts==r["actual_collections"],counts
    assert db.execute("PRAGMA quick_check").fetchall()==[("ok",)]
print("Verified K18 index and eleven collections")
PY
"$QMD" status | tee "$PILOT/results/k19-status-before.txt"
grep -Eq 'Total:[[:space:]]+118,?805 files indexed' "$PILOT/results/k19-status-before.txt"
PREP
# QMD rewrites its config as YAML; use the installed QMD YAML dependency.
pct exec 251 -- "$LAB/runtime/node-v24.24.0-linux-x64/bin/node" -e '
const fs = require("node:fs");
const yaml = require(process.argv[1] + "/app/node_modules/yaml");
const cfg = yaml.parse(fs.readFileSync(process.argv[2] + "/config/index.yml", "utf8"));
if (cfg?.models?.embed !== "http://192.168.0.171:6381/v1#/opt/tei/models/bge-m3") throw new Error("Unexpected QMD embed endpoint");
if (cfg?.models?.embedOptions?.revision !== "tei-bge-m3-1.8.2") throw new Error("Unexpected embedding revision");
console.log("QMD YAML endpoint and revision verified");
' "$LAB" "$PILOT"
# Preserve CPU reference vectors for parity.
pct exec 251 -- python3 - "$PILOT" <<'PY'
import json,sys,urllib.request
from pathlib import Path
p=Path(sys.argv[1])
texts=["PostgreSQL MVCC snapshots and concurrent readers and writers","Las versiones antiguas de las filas y su limpieza","ORA-01552 system rollback segment"]
def call(path,body=None):
    req=urllib.request.Request("http://192.168.0.171:6381"+path,data=json.dumps(body).encode() if body else None,headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(req,timeout=60) as r: return json.load(r)
i=call("/info")
assert i["model_id"]=="/opt/tei/models/bge-m3" and i["model_dtype"]=="float32",i
r=call("/v1/embeddings",{"model":i["model_id"],"input":texts,"encoding_format":"float"})
assert r["model"]==i["model_id"] and len(r["data"])==len(texts)
(p/"results/k19-cpu-parity.json").write_text(json.dumps({"info":i,"texts":texts,"data":r["data"]}))
print("CPU baseline captured")
PY
restore() {
    local rc=$?
    trap - EXIT INT TERM
    set +e
    echo "===== RESTORING CPU TEI ====="
    pct exec 256 -- systemctl stop tei-gpu.service
    local stoprc=$?
    pct exec 256 -- rm -f "$DROP"
    pct exec 256 -- systemctl daemon-reload
    pct exec 256 -- systemctl start tei-cpu.service
    local startrc=$?
    if [ "$stoprc" -ne 0 ] || [ "$startrc" -ne 0 ]; then
        echo "RESTORE FAILED: inspect CT256 services"; exit 1
    fi
    for i in $(seq 1 90); do
        if pct exec 251 -- curl -fsS --max-time 3 http://192.168.0.171:6381/info > /dev/null 2>&1; then
            if pct exec 251 -- python3 -c 'import json,urllib.request; i=json.load(urllib.request.urlopen("http://192.168.0.171:6381/info",timeout=3)); assert i["model_dtype"]=="float32" and i["model_id"]=="/opt/tei/models/bge-m3"'; then
                echo "CPU endpoint available"
                exit "$rc"
            fi
        fi
        sleep 2
    done
    echo "CPU readiness failed"; exit 1
}
trap restore EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
# Clone only the already-installed GPU service command, replacing its port.
# Runtime override is removed in restore; no persistent unit changes.
pct exec 256 -- python3 - "$DROP" <<'PY'
import re,shlex,subprocess,sys
from pathlib import Path
p=Path(sys.argv[1])
raw=subprocess.check_output(["systemctl","show","tei-gpu.service","-p","ExecStart","--value"],text=True)
assert raw.count("argv[]=")==1,raw
args=shlex.split(raw.split("argv[]=",1)[1].split(" ; ",1)[0])
assert args[0]=="/opt/tei/bin/text-embeddings-router",args
assert args[args.index("--port")+1]=="6380",args
assert args[args.index("--model-id")+1]=="/opt/tei/models/bge-m3",args
args[args.index("--port")+1]="6381"
# Only simple arguments are supported; refuse unexpected unit command.
assert all(re.fullmatch(r"[A-Za-z0-9_./:=,+-]+",a) for a in args),args
p.parent.mkdir(parents=True,exist_ok=True)
with p.open("x") as f: f.write("[Service]\nExecStart=\nExecStart="+" ".join(args)+"\n")
print("Temporary GPU command:",shlex.join(args))
PY
pct exec 256 -- systemctl stop tei-cpu.service
pct exec 256 -- systemctl daemon-reload
pct exec 256 -- systemctl start tei-gpu.service
pct exec 251 -- python3 -u - "$PILOT" <<'PY'
import json,math,sys,time,urllib.request
from pathlib import Path
p=Path(sys.argv[1])
a=json.loads((p/"results/k19-cpu-parity.json").read_text())
base="http://192.168.0.171:6381"
for attempt in range(90):
    try:
        with urllib.request.urlopen(base+"/info",timeout=3) as r: info=json.load(r)
        break
    except Exception: time.sleep(2)
else: raise RuntimeError("GPU endpoint not ready")
assert info["model_id"]==a["info"]["model_id"] and info["model_dtype"]=="float16",info
assert info["model_type"]==a["info"]["model_type"],info
assert info["sha"]==a["info"]["sha"],info
req=urllib.request.Request(base+"/v1/embeddings",data=json.dumps({"model":info["model_id"],"input":a["texts"],"encoding_format":"float"}).encode(),headers={"Content-Type":"application/json"})
with urllib.request.urlopen(req,timeout=30) as r: b=json.load(r)
assert b["model"]==info["model_id"]
aa={x["index"]:x["embedding"] for x in a["data"]}
bb={x["index"]:x["embedding"] for x in b["data"]}
assert aa.keys()==bb.keys()
for i,x in aa.items():
    y=bb[i]
    assert len(x)==len(y)==1024
    cos=sum(u*v for u,v in zip(x,y))/math.sqrt(sum(u*u for u in x)*sum(v*v for v in y))
    print("CPU/GPU cosine",i,cos,flush=True)
    assert cos>=.999,cos
(p/"results/k19-gpu-parity.json").write_text(json.dumps({"info":info,"data":b["data"]}))
print("GPU parity PASS")
PY
echo "===== QMD EMBEDDING ON GPU ====="
pct exec 251 -- bash -s <<'INNER'
set -Eeuo pipefail
LAB=/opt/skynet-qmd-lab-v1
PILOT="$LAB/k18-library-20261213-193035"
export PATH="$LAB/runtime/node-v24.24.0-linux-x64/bin:$PATH"
export XDG_CONFIG_HOME="$PILOT"
export XDG_CACHE_HOME="$PILOT/cache"
export QMD_CONFIG_DIR="$PILOT/config"
export INDEX_PATH="$PILOT/index.sqlite"
export QMD_FORCE_CPU=1
QMD="$LAB/app/node_modules/.bin/qmd"
cd "$PILOT"
# QMD session timeout is in minutes; completed hashes are reused on resume.
# Retain actual embed output for diagnostics, even from noninteractive pct exec.
time "$QMD" embed --timeout 120 2>&1 | tee "$PILOT/results/k19-embed-$(date -u +%Y%m%dT%H%M%SZ).log"
"$QMD" status | tee "$PILOT/results/k19-status-gpu.txt"
# QMD can return zero even when all chunks failed. Require complete documents.
grep -Eq 'Total:[[:space:]]+118,?805 files indexed' "$PILOT/results/k19-status-gpu.txt"
grep -Eq 'Vectors:[[:space:]]+[1-9][0-9,]* embedded' "$PILOT/results/k19-status-gpu.txt"
if grep -q 'Pending:' "$PILOT/results/k19-status-gpu.txt"; then
    echo "Incomplete embeddings; stopping before queries"; exit 1
fi
INNER
# Return CPU before retrieval; keep EXIT trap active until CPU is confirmed.
pct exec 256 -- systemctl stop tei-gpu.service
pct exec 256 -- rm -f "$DROP"
pct exec 256 -- systemctl daemon-reload
pct exec 256 -- systemctl start tei-cpu.service
pct exec 251 -- python3 -u - <<'PY'
import json,time,urllib.request
for i in range(90):
    try:
        with urllib.request.urlopen("http://192.168.0.171:6381/info",timeout=3) as r: info=json.load(r)
        if info["model_dtype"]=="float32" and info["model_id"]=="/opt/tei/models/bge-m3":
            print("CPU restored",info["model_id"])
            break
    except Exception: pass
    time.sleep(2)
else: raise RuntimeError("CPU endpoint not restored")
PY
trap - EXIT INT TERM
echo "===== K19 FULL-LIBRARY INDEX ON CPU ====="
pct exec 251 -- bash -s <<'INNER'
set -Eeuo pipefail
LAB=/opt/skynet-qmd-lab-v1
PILOT="$LAB/k18-library-20261213-193035"
export PATH="$LAB/runtime/node-v24.24.0-linux-x64/bin:$PATH"
export XDG_CONFIG_HOME="$PILOT"
export XDG_CACHE_HOME="$PILOT/cache"
export QMD_CONFIG_DIR="$PILOT/config"
export INDEX_PATH="$PILOT/index.sqlite"
export QMD_FORCE_CPU=1
QMD="$LAB/app/node_modules/.bin/qmd"
cd "$PILOT"
"$QMD" status | tee "$PILOT/results/k19-status-cpu.txt"
INNER
pct exec 251 -- python3 - "$PILOT" <<'PY'
import json,re,sqlite3,sys
from pathlib import Path
p=Path(sys.argv[1])
s=(p/"results/k19-status-cpu.txt").read_text()
assert re.search(r"Total:\s+118,?805 files indexed",s),s
m=re.search(r"Vectors:\s+([1-9][0-9,]*) embedded",s)
assert m and "Pending:" not in s,s
r=json.loads((p/"results/summary.json").read_text())
with sqlite3.connect((p/"index.sqlite").as_uri()+"?mode=ro",uri=True) as db:
    assert dict(db.execute("SELECT collection,count(*) FROM documents WHERE active=1 GROUP BY collection"))==r["actual_collections"]
    assert db.execute("PRAGMA quick_check").fetchall()==[("ok",)]
result={"status":"PASS","records":118805,"vectors":int(m[1].replace(",","")),"collections":11,"index_bytes":(p/"index.sqlite").stat().st_size,"cpu_restored":True,"output":str(p)}
(p/"results/k19-success.json").write_text(json.dumps(result,indent=2))
print("K19 SUMMARY",json.dumps(result))
PY
echo "===== K19 FULL LIBRARY EMBEDDED AND CPU RESTORED ====="
