#!/bin/bash

set -euo pipefail

PBS="192.168.0.242"
SKYNET="192.168.0.245"
MARKER="/var/lib/pbs-coordinator/offline"

SSH_OPTS=(-n -o BatchMode=yes -o ConnectTimeout=5)

exec 9>/run/lock/pbs-power.lock
flock -w 600 9

pbs_ssh() {
    ssh "${SSH_OPTS[@]}" root@"$PBS" "$@"
}

check_idle() {
    local NAS_TASKS SKY_TASKS PBS_TASKS

    NAS_TASKS=$(pvesh get /nodes/prxovi1/tasks \
        --source active --typefilter vzdump \
        --output-format json) || return 1

    SKY_TASKS=$(ssh "${SSH_OPTS[@]}" root@"$SKYNET" \
        'pvesh get /nodes/prxsky1/tasks --source active --typefilter vzdump --output-format json') || return 1

    PBS_TASKS=$(pbs_ssh \
        'proxmox-backup-manager task list --all 0 --output-format json') || return 1

    [[ "$NAS_TASKS" == "[]" ]] || return 1
    [[ "$SKY_TASKS" == "[]" ]] || return 1
    [[ "$PBS_TASKS" == "[]" ]] || return 1

    pbs_ssh 'python3 -c "
import json
with open(\"/run/proxmox-backup/active-operations/BCK2TB\") as f:
    data = json.load(f)
assert isinstance(data, list)
assert all(
    x[\"active_operations\"][\"read\"] == 0
    and x[\"active_operations\"][\"write\"] == 0
    for x in data
)
"' || return 1

    pbs_ssh '
        for disk in /dev/sda /dev/sdb; do
            smartctl -j -c "$disk" | python3 -c "
import json,sys
d=json.load(sys.stdin)
s=d[\"ata_smart_data\"][\"self_test\"][\"status\"][\"value\"]
assert (s & 240) != 240
" || exit 1
        done
    ' || return 1
}

restore_online() {
    pbs_ssh 'proxmox-backup-manager datastore update BCK2TB --delete maintenance-mode' &&
        rm -f "$MARKER"
}

echo "Comprobando tareas activas..."

if ! check_idle; then
    echo "PBS ocupado o estado desconocido. No se apaga."
    exit 1
fi

if [[ "${1:-}" == "--check" ]]; then
    echo "Comprobaciones OK. PBS permanece encendido."
    exit 0
fi

CONFIG=$(pbs_ssh \
    'proxmox-backup-manager datastore show BCK2TB --output-format json')

if ! printf '%s\n' "$CONFIG" | python3 -c '
import json,sys
d=json.load(sys.stdin)
assert not d.get("maintenance-mode")
'; then
    echo "Datastore en mantenimiento manual. No se apaga."
    exit 1
fi

mkdir -p -m 700 /var/lib/pbs-coordinator

echo "Bloqueando nuevas operaciones..."

touch "$MARKER"

if ! pbs_ssh 'proxmox-backup-manager datastore update BCK2TB --maintenance-mode offline'; then
    echo "ERROR: No se pudo confirmar el modo offline."
    exit 1
fi

if ! check_idle; then
    echo "Detectadas tareas activas. Cancelando apagado."
    restore_online
    exit 1
fi

echo "Sin operaciones activas. Apagando PBS..."

if ! pbs_ssh 'shutdown -h +1'; then
    echo "ERROR: No se pudo confirmar el apagado."
    exit 1
fi

echo "Esperando apagado de PBS..."

sleep 75

FAILURES=0

for i in {1..60}; do
    if ping -c 1 -W 2 "$PBS" >/dev/null 2>&1; then
        FAILURES=0
    else
        FAILURES=$((FAILURES + 1))
    fi

    if (( FAILURES >= 5 )); then
        echo "PBS ha dejado de responder."
        exit 0
    fi

    sleep 5
done

echo "ERROR: No se pudo confirmar el apagado."
exit 1
