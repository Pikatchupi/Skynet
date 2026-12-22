#!/bin/bash

set -euo pipefail

PBS="192.168.0.242"
TASMOTA="192.168.0.142"
MARKER="/var/lib/pbs-coordinator/offline"

SSH_OPTS=(-n -o BatchMode=yes -o ConnectTimeout=5)

exec 9>/run/lock/pbs-power.lock
flock -w 600 9

pbs_ssh() {
    ssh "${SSH_OPTS[@]}" root@"$PBS" "$@"
}

pbs_ready() {
    pbs_ssh 'systemctl is-active --quiet proxmox-backup-proxy &&
             mountpoint -q /mnt/datastore/BCK2TB' \
        >/dev/null 2>&1
}

pbs_online() {
    if [[ -f "$MARKER" ]]; then
        echo "Reactivando datastore BCK2TB."

        pbs_ssh 'proxmox-backup-manager datastore update BCK2TB --delete maintenance-mode'

        rm -f "$MARKER"
    fi
}

if pbs_ready; then
    pbs_online
    echo "PBS ya operativo."
    exit 0
fi

if ping -c 1 -W 2 "$PBS" >/dev/null 2>&1; then
    echo "PBS responde, esperando disponibilidad."
else
    echo "Encendiendo PBS mediante Tasmota."

    curl -fsS --max-time 10 \
        "http://$TASMOTA/cm?cmnd=Power1%20ON"

    echo
fi

for i in {1..60}; do
    if pbs_ready; then
        pbs_online
        echo "PBS operativo."
        exit 0
    fi

    sleep 5
done

echo "ERROR: PBS no disponible." >&2
exit 1
