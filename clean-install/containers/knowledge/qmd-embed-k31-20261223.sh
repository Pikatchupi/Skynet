#!/bin/bash
# Host prxsky1 only, authorized operator, candidate-specific K31 bulk procedure.
# Native QMD 2.9.0; never stops CT270/SKYDEV or writes production QMD.
set -Eeuo pipefail
[[ "$(hostname -s)" == prxsky1 ]]
OUT=/var/lib/skynet/knowledge/qmd/pilot-approved-20261223-092158
STAMP=$(date -u +%Y%m%d-%H%M%S)
CT_UNIT="skynet-qmd-k31-${STAMP}.service"
SERVICE=skynet-inference.service
RESTORE=0
CT_JOB=0

gpu_used() {
    nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | tr -d '[:space:]'
}
health() {
    local body
    for i in {1..90}; do
        if body=$(pct exec 272 -- curl -fsS --max-time 4 http://127.0.0.1:8134/health 2>/dev/null) &&
            printf '%s' "$body" | python3 -c 'import json,sys; d=json.load(sys.stdin);sys.exit(not(d.get("loaded") is True and d.get("model")=="qwen4-base"))'; then
            printf '%s\n' "$body"
            if pct exec 272 -- curl -fsS --max-time 5 http://127.0.0.1:8134/v1/models |
                python3 -c 'import json,sys;sys.exit(not any(x.get("id")=="qwen4-base" for x in json.load(sys.stdin).get("data",[])))'; then
                return 0
            fi
        fi
        sleep 2
    done
    return 1
}
wait_free() {
    local used
    for i in {1..60}; do
        used=$(gpu_used)
        if [[ "$used" =~ ^[0-9]+$ ]] && (( used <= 1024 )); then
            echo "GPU_FREE_MIB=$used"
            return 0
        fi
        sleep 2
    done
    return 1
}
cleanup() {
    local rc=$?
    trap - EXIT INT TERM
    set +e
    if (( CT_JOB )); then
        echo "===== CERRAR UNICAMENTE JOB GPU QMD ====="
        pct exec 270 -- systemctl stop "$CT_UNIT"
        local state pgrc
        if ! state=$(pct exec 270 -- systemctl show "$CT_UNIT" -p ActiveState --value 2>/dev/null) ||
            [[ "$state" != inactive && "$state" != failed ]]; then
            echo "CRITICAL: no se confirma la parada del job QMD; no arrancar Basalt a ciegas"
            exit 91
        fi
        pct exec 270 -- pgrep -af '[q]md.js (embed|update)'
        pgrc=$?
        if (( pgrc != 1 )); then
            echo "CRITICAL: trabajo QMD activo o estado no verificable; no arrancar Basalt"
            exit 91
        fi
    fi
    if (( RESTORE )); then
        echo "===== RESTAURAR BASALT CT272 ====="
        if ! pct exec 272 -- systemctl is-active --quiet "$SERVICE"; then
            if ! wait_free; then
                echo "CRITICAL: GPU no liberada, no arrancar Basalt a ciegas"
                nvidia-smi
                exit 92
            fi
            pct exec 272 -- systemctl start "$SERVICE" || exit 93
        fi
        health || { echo "CRITICAL: Basalt no recupera health/models"; exit 94; }
        nvidia-smi
        echo "BASALT_RESTAURADO"
    fi
    echo "K31_GPU_RC=$rc"
    exit "$rc"
}
trap cleanup EXIT
trap 'exit 143' TERM
trap 'exit 130' INT

exec 9>/run/lock/skynet-knowledge-gpu.lock
flock -n 9
pct config 270 | grep -Fxq 'hostname: skynet-knowledge'
pct config 272 | grep -Fxq 'hostname: skynet-inference'
echo "===== K31 PREFLIGHT ====="
pct exec 272 -- systemctl is-active --quiet "$SERVICE"
health
nvidia-smi
APPS=$(nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv,noheader,nounits)
if [[ -n "$APPS" ]] && grep -viq 'basalt' <<< "$APPS"; then
    echo "ERROR: existe otro proceso GPU"
    printf '%s\n' "$APPS"
    exit 1
fi
if pct exec 270 -- pgrep -af '[q]md.js (embed|update)'; then
    echo "ERROR: existe un trabajo QMD activo"
    exit 1
fi

# Check the actual candidate, model and prior vectors without altering runtime.
pct exec 270 -- bash -s -- "$OUT" "$STAMP" <<'SH'
set -Eeuo pipefail
OUT="$1"
STAMP="$2"
test -f "$OUT/index.sqlite"
test -f "$OUT/backup-pre-r05/index.sqlite"
test -f "$OUT/r05-stage/manifest-additions.json"
set -a
. /etc/skynet/knowledge/qmd.env
set +a
[[ "$INDEX_PATH" != "$OUT/index.sqlite" ]]
[[ "$QMD_CONFIG_DIR" != "$OUT/config" ]]
echo "b5ce9d77a3fc4b3b39ccb5643c36777911cc4eb46a66962eadfa3f5f60490d63  $QMD_EMBED_MODEL" | sha256sum -c -
export INDEX_PATH="$OUT/index.sqlite"
export QMD_CONFIG_DIR="$OUT/config" XDG_CONFIG_HOME="$OUT/config"
export QMD_FORCE_CPU=1 QMD_EMBED_PARALLELISM=2
export NO_COLOR=1
unset QMD_LLAMA_GPU
cd "$OUT"
qmd() {
    runuser -u skynet-qmd -- /usr/local/bin/node /opt/skynet/qmd/app/node_modules/@tobilu/qmd/dist/cli/qmd.js "$@"
}
qmd status | tee "$OUT/status-pre-k31-$STAMP.txt"
# Fail closed on unexpected status format; skip GPU if no pending documents.
# Also verify all previous vector storage shadow rows before appending.
/opt/skynet/mineru/bin/python - "$OUT" "$STAMP" <<'PY'
import json,re,sqlite3,sys
from collections import Counter
from pathlib import Path
p=Path(sys.argv[1])
stamp=sys.argv[2]
status=re.sub(r"\x1b\[[0-9;]*m","",(p/f"status-pre-k31-{stamp}.txt").read_text())
m=re.search(r"Total:\s*([0-9,]+)\s+files indexed",status)
assert m and int(m[1].replace(",",""))==122490,status
pending=re.search(r"Pending:\s*([0-9,]+)",status)
n=int(pending[1].replace(",","")) if pending else 0
assert pending or "Pending:" not in status,status
def db(path):
    return sqlite3.connect(path.as_uri()+"?mode=ro",uri=True)
with db(p/"backup-pre-r05/index.sqlite") as old, db(p/"index.sqlite") as cur:
    assert cur.execute("SELECT COUNT(*) FROM documents WHERE active=1").fetchone()[0]==122490
    assert old.execute("SELECT COUNT(*) FROM content_vectors").fetchone()[0]==6608
    assert cur.execute("SELECT COUNT(*) FROM content_vectors").fetchone()[0]==6608
    tables=list(old.execute("SELECT name FROM sqlite_master WHERE type='table' AND name GLOB 'vectors_by_collection_*' ORDER BY name"))
    assert any("vector_chunks" in t[0] for t in tables),tables
    for (name,) in tables:
        # Shadow tables are regular SQLite tables. Exact multiset comparison
        # includes raw vector chunk BLOBs, metadata, slot maps and row IDs.
        ident='"'+name.replace('"','""')+'"'
        a=Counter(old.execute("SELECT * FROM "+ident))
        b=Counter(cur.execute("SELECT * FROM "+ident))
        assert a==b, f"VECTOR_STORAGE_CHANGED: {name}"
    print("PRIOR_VECTOR_STORAGE_EQUAL",len(tables),"shadow tables")
    print("VECTOR_ROW_MAP_SCHEMA",list(cur.execute("PRAGMA table_info(vector_rows)")))
    print("VECTOR_SLOT_MAP_SCHEMA",list(cur.execute("PRAGMA table_info(vectors_by_collection_rowids)")))
print("PENDING_DOCUMENTS="+str(n))
(p/f"pending-k31-{stamp}.txt").write_text(str(n)+"\n")
PY
SH
PENDING=$(pct exec 270 -- cat "$OUT/pending-k31-$STAMP.txt")
[[ "$PENDING" =~ ^[0-9]+$ ]]
if (( PENDING == 0 )); then
    echo "NO_PENDING_EMBEDDINGS"
    exit 0
fi

echo "===== BACKUP CONSISTENTE PRE K31 ====="
pct exec 270 -- bash -s -- "$OUT" "$STAMP" <<'SH'
set -Eeuo pipefail
OUT="$1"
BKP="$OUT/backup-pre-k31-$2"
mkdir "$BKP"
cp -a --reflink=auto "$OUT/sources" "$OUT/config" "$OUT/manifest.json" "$OUT/selection.json" "$OUT/processor.mjs" "$BKP/"
/opt/skynet/mineru/bin/python - "$OUT" "$BKP" <<'PY'
import sqlite3,sys
from pathlib import Path
p,b=map(Path,sys.argv[1:])
with sqlite3.connect((p/"index.sqlite").as_uri()+"?mode=ro",uri=True) as src, sqlite3.connect(b/"index.sqlite") as dst:
    src.backup(dst)
    assert dst.execute("PRAGMA quick_check").fetchall()==[("ok",)]
print("SQLITE_BACKUP_PRE_K31_OK",b)
PY
SH

echo "===== VULKAN COMO SKYNET-QMD ====="
VULKAN=$(pct exec 270 -- runuser -u skynet-qmd -- env VK_DRIVER_FILES=/usr/share/vulkan/icd.d/nvidia_icd.json vulkaninfo --summary 2>&1)
printf '%s\n' "$VULKAN"
grep -q 'PHYSICAL_DEVICE_TYPE_DISCRETE_GPU' <<< "$VULKAN"
grep -q 'NVIDIA GeForce RTX 4060 Ti' <<< "$VULKAN"

echo "===== VENTANA GPU K31 ====="
RESTORE=1
pct exec 272 -- systemctl stop "$SERVICE"
wait_free || { echo "ERROR: GPU ocupada tras detener Basalt"; exit 2; }
FREE_MIB=$(gpu_used)
[[ "$FREE_MIB" =~ ^[0-9]+$ ]]
if pct exec 272 -- systemctl is-active --quiet "$SERVICE"; then
    echo "ERROR: Basalt sigue activo"
    exit 3
fi
APPS=$(nvidia-smi --query-compute-apps=pid,process_name,used_memory --format=csv,noheader,nounits)
if [[ -n "$APPS" ]]; then
    echo "ERROR: otro proceso de computación GPU sigue activo"
    printf '%s\n' "$APPS"
    exit 3
fi

CT_JOB=1
pct exec 270 -- systemd-run --unit="$CT_UNIT" \
    --property=Type=exec --property=RemainAfterExit=yes \
    --property=TimeoutStopSec=120 \
    /bin/bash -c '
        set -Eeuo pipefail
        OUT="$1"
        STAMP="$2"
        set -a
        . /etc/skynet/knowledge/qmd.env
        set +a
        export INDEX_PATH="$OUT/index.sqlite"
        export QMD_CONFIG_DIR="$OUT/config" XDG_CONFIG_HOME="$OUT/config"
        unset QMD_FORCE_CPU
        export QMD_LLAMA_GPU=vulkan QMD_EMBED_PARALLELISM=1
        export VK_DRIVER_FILES=/usr/share/vulkan/icd.d/nvidia_icd.json
        export NO_COLOR=1
        cd "$OUT"
        qmd() {
            runuser -u skynet-qmd -- /usr/local/bin/node /opt/skynet/qmd/app/node_modules/@tobilu/qmd/dist/cli/qmd.js "$@"
        }
        echo "K31_GPU_START backend=$QMD_LLAMA_GPU parallelism=$QMD_EMBED_PARALLELISM"
        qmd embed --timeout 120
        qmd status | tee "$OUT/status-post-k31-$STAMP.txt"
    ' -- "$OUT" "$STAMP"

echo "CT270_UNIT=$CT_UNIT"
START=$SECONDS
GPU_OBSERVED=0
LAST_GPU_ACTIVITY=$START
LAST_LOG=0
while :; do
    STATE=$(pct exec 270 -- systemctl show "$CT_UNIT" -p ActiveState -p SubState -p Result -p ExecMainStatus)
    LOG=$(pct exec 270 -- journalctl -u "$CT_UNIT" --no-pager -o cat -n 100)
    if grep -Eiq 'fall(ing)?[[:space:]-]*back to (the )?CPU|CPU fallback|GPU.*not available.*CPU|GPU.*unavailable.*CPU' <<< "$LOG"; then
        printf '%s\n' "$LOG"
        echo "ERROR: posible fallback CPU, abortar y conservar progreso"
        exit 4
    fi
    METRICS=$(nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader,nounits)
    IFS=',' read -r USED UTIL <<< "$METRICS"
    USED=${USED//[[:space:]]/}
    UTIL=${UTIL//[[:space:]]/}
    if [[ "$USED" =~ ^[0-9]+$ && "$UTIL" =~ ^[0-9]+$ ]] &&
       (( USED > FREE_MIB + 100 && UTIL > 0 )); then
        if (( ! GPU_OBSERVED )); then
            echo "GPU_ACTIVITY_OBSERVED used_mib=$USED utilization=$UTIL"
            nvidia-smi
        fi
        GPU_OBSERVED=1
        LAST_GPU_ACTIVITY=$SECONDS
    fi
    if (( SECONDS - LAST_LOG >= 60 )); then
        echo "GPU used_mib=$USED utilization=$UTIL elapsed_seconds=$((SECONDS-START))"
        printf '%s\n' "$LOG" | tail -n 12
        LAST_LOG=$SECONDS
    fi
    if grep -qx 'SubState=exited' <<< "$STATE"; then
        grep -qx 'Result=success' <<< "$STATE"
        grep -qx 'ExecMainStatus=0' <<< "$STATE"
        break
    fi
    if grep -Eq '^ActiveState=(failed|inactive)$' <<< "$STATE"; then
        printf '%s\n' "$STATE" "$LOG"
        exit 5
    fi
    if (( SECONDS - LAST_GPU_ACTIVITY >= 600 )); then
        echo "ERROR: sin evidencia de actividad GPU durante 10 minutos; detener trabajo propio"
        printf '%s\n' "$LOG"
        exit 6
    fi
    sleep 5
done
printf '%s\n' "$LOG" | tail -n 30
(( GPU_OBSERVED )) || { echo "ERROR: sin evidencia de GPU"; exit 7; }

echo "===== ESTADO FINAL QMD ====="
pct exec 270 -- /opt/skynet/mineru/bin/python - "$OUT" "$STAMP" <<'PY'
import re,sqlite3,sys
from pathlib import Path
p=Path(sys.argv[1])
s=(p/f"status-post-k31-{sys.argv[2]}.txt").read_text()
s=re.sub(r"\x1b\[[0-9;]*m","",s)
print(s)
total=re.search(r"Total:\s*([0-9,]+)\s+files indexed",s)
assert total and int(total[1].replace(",",""))==122490
pending=re.search(r"Pending:\s*([0-9,]+)",s)
assert (pending is None and "Pending:" not in s) or int(pending[1].replace(",",""))==0
with sqlite3.connect((p/"backup-pre-r05/index.sqlite").as_uri()+"?mode=ro",uri=True) as old, sqlite3.connect((p/"index.sqlite").as_uri()+"?mode=ro",uri=True) as cur:
    prior=set(old.execute("SELECT * FROM content_vectors"))
    now=set(cur.execute("SELECT * FROM content_vectors"))
    assert len(prior)==6608 and prior<=now, "Existing vector records missing or modified"
    print("EXISTING_VECTOR_RECORDS_PRESERVED",len(prior))
    print("FINAL_VECTOR_RECORDS",len(now))
    assert cur.execute("PRAGMA quick_check").fetchall()==[("ok",)]
print("QMD_GPU_EMBEDDING_COMPLETE")
PY
echo "K31_EMBED_SECONDS=$((SECONDS-START))"
# EXIT restores Basalt, regardless of earlier errors.
