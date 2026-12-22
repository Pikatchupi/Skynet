#!/bin/bash

set -Eeuo pipefail
umask 077

PBS="192.168.0.242"
SKYNET="192.168.0.245"
STORAGE="PBS-BCK2TB"
DATASTORE="BCK2TB"
DISABLE_FLAG="/var/lib/pbs-nightly/disabled"
REPORT_DIR="/var/lib/pbs-coordinator/reports"

SSH_OPTS=(-n -o BatchMode=yes -o ConnectTimeout=5)
DAY=$(date +%u)
DOM=$(date +%-d)
STARTED=0
FAILED=0
RUN_ID=$(date +%Y%m%d-%H%M%S)
BEGIN=$(date -Is)

log() {
    echo "[$(date '+%F %T')] $*"
}

exec 9>/run/lock/pbs-nightly.lock
flock -n 9 || exit 1

mkdir -p "$REPORT_DIR"
chmod 700 "$REPORT_DIR"

EVENTS="$REPORT_DIR/$RUN_ID.tsv"
touch "$EVENTS"

event() {
    printf '%s\t%s\t%s\t%s\n' \
        "$(date -Is)" "$1" "$2" "$3" >> "$EVENTS"
}

finish() {
    local rc=$?
    trap - EXIT
    set +e

    python3 - "$EVENTS" "$REPORT_DIR" "$RUN_ID" \
        "$BEGIN" "$rc" <<'PY'
import sys, json, os
from datetime import datetime
from pathlib import Path

events, directory, run_id, begin, rc = sys.argv[1:]
directory = Path(directory)

steps = []
for line in Path(events).read_text().splitlines():
    timestamp, name, status, code = line.split("\t")
    steps.append({
        "timestamp": timestamp,
        "name": name,
        "status": status,
        "exit_code": int(code)
    })

status = "ERROR" if int(rc) else "OK"
if any(s["status"] == "SUSPENDED" for s in steps):
    status = "SUSPENDED"

report = {
    "schema_version": 1,
    "run_id": run_id,
    "started_at": begin,
    "finished_at": datetime.now().astimezone().isoformat(),
    "status": status,
    "exit_code": int(rc),
    "steps": steps
}

data = json.dumps(report, indent=2) + "\n"

(directory / f"{run_id}.json").write_text(data)
tmp = directory / ".latest.json.tmp"
tmp.write_text(data)
os.replace(tmp, directory / "latest.json")

print("RESULTADO GLOBAL:", status)
for step in steps:
    print(step["name"], step["status"])
PY
    local report_rc=$?
    if (( report_rc != 0 )); then
        log "ERROR: no se pudo generar el informe JSON"
        rc=1
    fi

    if (( rc != 0 )); then
        log "ERROR: revisar coordinador y estado PBS"
    fi

    exit "$rc"
}

trap finish EXIT

pbs_ssh() {
    ssh "${SSH_OPTS[@]}" root@"$PBS" "$@"
}

sky_ssh() {
    ssh "${SSH_OPTS[@]}" root@"$SKYNET" "$@"
}

run_step() {
    local name="$1"
    shift
    local rc

    log "INICIO: $name"

    if "$@"; then
        event "$name" OK 0
        log "OK: $name"
    else
        rc=$?
        event "$name" ERROR "$rc"
        log "ERROR: $name (RC=$rc)"
        FAILED=1
    fi
}

backup_pool() {
    local pool="$1"
    local inventory ids

    inventory=$(sky_ssh \
        "pvesh get /pools/$pool --output-format json") \
        || return 1

    ids=$(printf '%s' "$inventory" | python3 -c '
import json, sys

data = json.load(sys.stdin)
members = [
    m for m in data["members"]
    if m.get("type") in ("lxc", "qemu")
    and not m.get("template", 0)
]

if not members:
    sys.exit("ERROR: pool vacio")

if any(m.get("node") != "prxsky1" for m in members):
    sys.exit("ERROR: miembro en nodo inesperado")

print(" ".join(str(int(m["vmid"])) for m in members))
') || return 1

    [[ -n "$ids" ]] || return 1

    log "POOL $pool: $ids"

    sky_ssh "vzdump $ids \
        --storage $STORAGE --mode snapshot \
        --prune-backups keep-all=1 \
        --notification-mode notification-system \
        --notes-template '{{guestname}}'"
}

backup_infra() (
    umask 022

    vzdump 101 106 107 108 110 112 120 \
        --storage "$STORAGE" --mode snapshot \
        --compress zstd \
        --prune-backups keep-all=1 \
        --notification-mode notification-system \
        --notes-template '{{guestname}}'
)

log "========== INICIO BACKUP NOCTURNO =========="

if [[ -f "$DISABLE_FLAG" ]]; then
    log "Backup suspendido: $(cat "$DISABLE_FLAG")"
    event coordinator SUSPENDED 0
    exit 0
fi

if ! ping -c 2 -W 2 "$PBS" >/dev/null 2>&1; then
    STARTED=1
fi

run_step power_on /usr/local/sbin/pbs-power-on.sh

if (( FAILED != 0 )); then
    exit 1
fi

run_step backup_skynet backup_pool SKYNET
run_step backup_infra backup_infra

if (( DAY == 7 )); then
    run_step backup_skydev backup_pool SKYDEV
else
    event backup_skydev NOT_SCHEDULED 0
fi

# No ejecutar mantenimiento ni apagar PBS
# si ha fallado alguna copia.
if (( FAILED != 0 )); then
    log "Alguna copia ha fallado. PBS queda encendido."
    event maintenance SKIPPED 0
    event power_off SKIPPED 0
    exit 1
fi

run_step prune pbs_ssh \
    'proxmox-backup-manager prune-job run retencion-bck2tb'

if (( FAILED == 0 )); then
    case "$DAY" in
        3)
            if (( DOM <= 7 )); then
                run_step smart_long pbs_ssh \
                    '/usr/local/sbin/pbs-smart-test.sh long'
            else
                run_step smart_short pbs_ssh \
                    '/usr/local/sbin/pbs-smart-test.sh short'
            fi
            ;;
        6)
            run_step garbage_collection pbs_ssh \
                "proxmox-backup-manager garbage-collection start $DATASTORE"
            ;;
        7)
            run_step verify pbs_ssh \
                "proxmox-backup-manager verify $DATASTORE \
                --ignore-verified true --outdated-after 30"
            ;;
        *)
            event periodic_maintenance NOT_SCHEDULED 0
            ;;
    esac
fi

if (( FAILED != 0 )); then
    log "Error de mantenimiento. PBS queda encendido."
    event power_off SKIPPED 0
    exit 1
fi

if (( STARTED == 1 )); then
    run_step power_off /usr/local/sbin/pbs-power-off.sh
else
    log "PBS estaba encendido. Se deja encendido."
    event power_off NOT_REQUIRED 0
fi

log "========== FIN BACKUP NOCTURNO =========="

exit "$FAILED"
