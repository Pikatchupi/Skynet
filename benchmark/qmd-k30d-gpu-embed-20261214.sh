#!/usr/bin/env bash
# K30-D: use the existing TEI GPU for the isolated curated QMD index.
# Run on prxsky1 only, during the approved maintenance window.
set -Eeuo pipefail

PILOT=/home/qmd-test/k30-hybrid-20261214
UNIT=skynet-b15d-correo-test.service
BCFG=/root/skynet-lab/b15d-correo-test-1797194993.json
DROP=/run/systemd/system/tei-gpu.service.d/99-skynet-k30d.conf
NODE=/opt/qmd-runtime/node-v24.24.0-linux-x64/bin/node
QMD=/opt/qmd-validation/dist/cli/qmd.js
BASE=http://192.168.0.171:6381
RESULT=/root/skynet-k30d-$(date +%Y%m%d-%H%M%S)
mkdir -m 700 "$RESULT"

qmd() {
    as_test env \
        "PATH=/opt/qmd-runtime/node-v24.24.0-linux-x64/bin:/usr/bin:/bin" \
        "QMD_CONFIG_DIR=$PILOT/config" "XDG_CONFIG_HOME=$PILOT/config" \
        "XDG_CACHE_HOME=$PILOT/cache" "INDEX_PATH=$PILOT/index.sqlite" \
        QMD_FORCE_CPU=1 "$NODE" "$QMD" "$@"
}
# runuser preserves cwd; explicitly enter the accessible pilot before Node.
as_test() {
    pct exec 259 -- runuser -u qmd-test -- bash -c '
        cd "$1" || exit 1
        shift
        exec "$@"
    ' bash "$PILOT" "$@"
}

echo "===== K30-D PREFLIGHT ====="
echo "HOST RESULTS=$RESULT"
test "$(pct exec 250 -- systemctl is-active "$UNIT")" = active
test "$(pct exec 256 -- systemctl is-active tei-cpu.service)" = active
test "$(pct exec 256 -- systemctl is-active tei-gpu.service || true)" = inactive
pct exec 256 -- test ! -e "$DROP"
pct exec 250 -- test -s "$BCFG"
pct exec 250 -- sha256sum "$BCFG" | tee "$RESULT/basalt-config.sha256"
pct exec 250 -- python3 - "$UNIT" "$BCFG" <<'PY'
import shlex,subprocess,sys
unit,cfg=sys.argv[1:]
raw=subprocess.check_output(["systemctl","show",unit,"-p","ExecStart","--value"],text=True)
assert raw.count("argv[]=")==1,raw
args=shlex.split(raw.split("argv[]=",1)[1].split(" ; ",1)[0])
assert args==["/opt/basalt-ada/bin/basalt","serve","--config",cfg,"--max-running","1","--health-loading","503"],args
print("B15-D exact restart command verified")
PY
pct exec 250 -- systemctl show "$UNIT" -p ExecStart -p ActiveState -p MainPID > "$RESULT/basalt-before.txt"
nvidia-smi --query-compute-apps=pid,process_name,used_gpu_memory --format=csv,noheader | tee "$RESULT/gpu-before.txt"
python3 - "$RESULT/gpu-before.txt" <<'PY'
import csv,sys
with open(sys.argv[1]) as f: rows=list(csv.reader(f,skipinitialspace=True))
assert len(rows)==1 and rows[0][1].strip()=="/opt/basalt-ada/bin/basalt",rows
print("Only expected Basalt GPU process detected")
PY
as_test "$NODE" -e '
const fs=require("node:fs");
const yaml=require("/opt/qmd-validation/node_modules/yaml");
const c=yaml.parse(fs.readFileSync(process.argv[1]+"/config/index.yml","utf8"));
if(c.models?.embed!=="http://192.168.0.171:6381/v1#/opt/tei/models/bge-m3" || c.models?.embedOptions?.revision!=="tei-bge-m3-1.8.2") throw Error("Unexpected embedding configuration");
console.log("QMD endpoint and revision verified");
' "$PILOT"
as_test python3 - "$PILOT" <<'PY'
import json,sqlite3,sys,hashlib
from pathlib import Path
p=Path(sys.argv[1]); c=Path("/home/qmd-test/k30-curated-20261214-220551")
for m in json.loads((c/"audit/manifest-curated.json").read_text()):
    assert hashlib.sha256((c/"library"/m["file"]).read_bytes()).hexdigest()==m["curated_sha256"],m
with sqlite3.connect((p/"index.sqlite").as_uri()+"?mode=ro",uri=True) as db:
    counts=dict(db.execute("SELECT collection,count(*) FROM documents WHERE active=1 GROUP BY collection"))
    assert counts=={"mineru-oracle-19c":5,"mineru-postgresql-14-25":1},counts
    assert db.execute("PRAGMA quick_check").fetchall()==[("ok",)]
print("Curated hashes, six indexed files and SQLite integrity PASS")
PY
qmd status | tee "$RESULT/status-before.txt"
grep -Eq 'Total:[[:space:]]+6 files indexed' "$RESULT/status-before.txt"
grep -Eq 'Vectors:[[:space:]]+0 embedded' "$RESULT/status-before.txt"
grep -Eq 'Pending:[[:space:]]+6 need embedding' "$RESULT/status-before.txt"

# Reference vectors on CPU, and repeat the same requests on GPU.
parity() {
    as_test python3 -u - "$PILOT" "$1" <<'PY'
import json,math,sys,time,urllib.request
from pathlib import Path
p=Path(sys.argv[1]); mode=sys.argv[2]; base="http://192.168.0.171:6381"
texts=["Oracle V$UNDOSTAT undo space statistics","PostgreSQL pg_stat_activity monitoring","Causa y acción oficial de ORA-01552"]
def call(path,body=None,timeout=30):
    req=urllib.request.Request(base+path,data=json.dumps(body).encode() if body is not None else None,headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(req,timeout=timeout) as r: return json.load(r)
dtype="float16" if mode=="gpu" else "float32"
for _ in range(90):
    try:
        info=call("/info",timeout=3)
        if info["model_dtype"]==dtype: break
    except Exception: pass
    time.sleep(2)
else: raise RuntimeError("TEI endpoint not ready: "+mode)
assert info["model_id"]=="/opt/tei/models/bge-m3",info
assert info["version"]=="1.8.2" and info["model_type"]=={"embedding":{"pooling":"cls"}},info
r=call("/v1/embeddings",{"model":info["model_id"],"input":texts,"encoding_format":"float"})
assert r["model"]==info["model_id"]
vectors={x["index"]:x["embedding"] for x in r["data"]}
assert set(vectors)=={0,1,2}
for v in vectors.values(): assert len(v)==1024 and all(math.isfinite(x) for x in v) and any(v)
if mode!="cpu":
    old=json.loads((p/"results/k30d-cpu-parity.json").read_text())
    assert info["sha"]==old["info"]["sha"] and info["model_type"]==old["info"]["model_type"]
    assert info["model_sha"]==old["info"]["model_sha"]
    ref={x["index"]:x["embedding"] for x in old["data"]}
    for i,v in vectors.items():
        w=ref[i]
        cos=sum(a*b for a,b in zip(v,w))/math.sqrt(sum(a*a for a in v)*sum(b*b for b in w))
        print(mode,"cosine",i,cos,flush=True)
        assert cos>=.999,cos
(p/"results"/("k30d-"+mode+"-parity.json")).write_text(json.dumps({"info":info,"texts":texts,"data":r["data"]}))
print("TEI",mode,"PASS")
PY
}
parity cpu

basalt_touched=0
tei_touched=0
restore() {
    local rc=$? bad=0
    trap - EXIT INT TERM
    set +e
    echo "===== RESTORATION ====="
    if (( tei_touched )); then
        pct exec 256 -- systemctl stop tei-gpu.service || bad=1
        pct exec 256 -- rm -f "$DROP" || bad=1
        pct exec 256 -- systemctl daemon-reload || bad=1
        pct exec 256 -- systemctl start tei-cpu.service || bad=1
        parity restored || bad=1
    fi
    if (( basalt_touched )); then
        if pct exec 250 -- systemctl is-active --quiet "$UNIT"; then
            echo "Basalt already active"
        elif [ -n "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ]; then
            echo "GPU still occupied: refusing to start Basalt"
            bad=1
        elif [ "$(pct exec 250 -- systemctl show "$UNIT" -p LoadState --value)" = loaded ]; then
            pct exec 250 -- systemctl start "$UNIT" || bad=1
        else
            pct exec 250 -- systemd-run --unit=skynet-b15d-correo-test \
                --description="Skynet B15-D baseline" \
                /opt/basalt-ada/bin/basalt serve --config "$BCFG" \
                --max-running 1 --health-loading 503 || bad=1
        fi
        local ready=0
        for i in $(seq 1 60); do
            if pct exec 250 -- curl -fsS --max-time 3 http://127.0.0.1:8134/health > "$RESULT/basalt-health.json"; then
                ready=1
                break
            fi
            sleep 2
        done
        if (( ready )); then
            cat "$RESULT/basalt-health.json"
            pct exec 250 -- curl -fsS --max-time 5 http://127.0.0.1:8134/v1/models > "$RESULT/basalt-models.json" || bad=1
            cat "$RESULT/basalt-models.json"
            pct exec 250 -- sha256sum "$BCFG" | diff - "$RESULT/basalt-config.sha256" || bad=1
        else
            echo "Basalt readiness failed; inspect unit journal"
            bad=1
        fi
    fi
    nvidia-smi
    if (( bad )); then echo "RESTORATION FAILED: inspect logs"; exit 1; fi
    if (( rc )); then echo "INDEXING FAILED rc=$rc; services restored"; exit "$rc"; fi
    qmd status | tee "$RESULT/status-cpu.txt"
    local status_rc=${PIPESTATUS[0]}
    if (( status_rc )); then exit "$status_rc"; fi
    if ! grep -Eq 'Vectors:[[:space:]]+[1-9][0-9,]* embedded' "$RESULT/status-cpu.txt" || grep -q 'Pending:' "$RESULT/status-cpu.txt"; then
        echo "INCOMPLETE EMBEDDINGS"; exit 1
    fi
    echo "===== K30-D EMBEDDINGS AND RESTORATION PASS ====="
    echo "HOST RESULTS=$RESULT"
    echo "QMD RESULTS=$PILOT/results"
}
trap restore EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

echo "===== RELEASE B15-D GPU ====="
basalt_touched=1
pct exec 250 -- systemctl stop "$UNIT"
for i in $(seq 1 30); do
    if [ -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)" ]; then break; fi
    sleep 1
done
test -z "$(nvidia-smi --query-compute-apps=pid --format=csv,noheader)"

echo "===== SWITCH EXISTING TEI TO GPU ====="
tei_touched=1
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
assert all(re.fullmatch(r"[A-Za-z0-9_./:=,+-]+",a) for a in args),args
p.parent.mkdir(parents=True,exist_ok=True)
with p.open("x") as f: f.write("[Service]\nExecStart=\nExecStart="+" ".join(args)+"\n")
print("Temporary GPU command:",shlex.join(args))
PY
pct exec 256 -- systemctl stop tei-cpu.service
pct exec 256 -- systemctl daemon-reload
pct exec 256 -- systemctl start tei-gpu.service
parity gpu

echo "===== QMD NATIVE EMBEDDING ====="
time qmd embed --timeout 10 2>&1 | tee "$RESULT/embed.log"
qmd status | tee "$RESULT/status-gpu.txt"
grep -Eq 'Total:[[:space:]]+6 files indexed' "$RESULT/status-gpu.txt"
grep -Eq 'Vectors:[[:space:]]+[1-9][0-9,]* embedded' "$RESULT/status-gpu.txt"
if grep -q 'Pending:' "$RESULT/status-gpu.txt"; then
    echo "Incomplete embeddings; stop before queries"
    exit 1
fi
echo "QMD reports all six documents embedded; check chunk-level log"
# EXIT trap restores both services even if the embedding command failed.
