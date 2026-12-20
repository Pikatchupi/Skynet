#!/bin/bash
# Ejecutar exclusivamente en prxsky1 durante una ventana autorizada.
set -Eeuo pipefail

[[ "$(hostname -s)" == prxsky1 ]]
pct config 270 | grep -Fxq 'hostname: skynet-knowledge'
SERVICE=skynet-inference-ada02.service
RESTORE=0
LOG=/root/skynet-knowledge-conversion.log
exec > >(tee -a "$LOG") 2>&1

gpu_used() {
    nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits
}
health() {
    for i in {1..60}; do
        local body
        if body=$(pct exec 250 -- curl -fsS --max-time 4 http://127.0.0.1:8134/health 2>/dev/null) &&
           printf "%s" "$body" | python3 -c 'import json,sys; sys.exit(0 if json.load(sys.stdin).get("loaded") is True else 1)'; then
            printf "%s\n" "$body"
            return 0
        fi
        sleep 2
    done
    return 1
}
cleanup() {
    local rc=$?
    trap - EXIT
    set +e
    if (( RESTORE )); then
        echo "===== RESTAURAR BASALT ====="
        if ! pct exec 250 -- systemctl is-active --quiet "$SERVICE"; then
            local used
            used=$(gpu_used)
            if [[ ! "$used" =~ ^[0-9]+$ ]]; then
                echo "CRITICAL: no se pudo comprobar VRAM; revisar manualmente"
                exit 90
            fi
            if (( used > 1024 )); then
                echo "VRAM aun ocupada; detener exclusivamente CT270"
                if [[ "$(pct status 270)" == "status: running" ]]; then
                    pct stop 270 || exit 91
                fi
                sleep 5
                used=$(gpu_used)
            fi
            if [[ ! "$used" =~ ^[0-9]+$ ]] || (( used > 1024 )); then
                echo "CRITICAL: GPU no liberada; no arrancar Basalt a ciegas"
                exit 92
            fi
            pct exec 250 -- systemctl start "$SERVICE" || exit 93
        fi
        health || { echo "CRITICAL: Basalt no recupera health"; exit 94; }
        echo "BASALT RESTAURADO"
    fi
    echo "CONVERSION_RC=$rc"
    exit "$rc"
}
trap cleanup EXIT
trap 'exit 143' TERM
trap 'exit 130' INT

exec 9>/run/lock/skynet-knowledge-gpu.lock
flock -n 9
[[ $# -ge 1 ]]
APP=/opt/skynet/knowledge/convert.py

echo "===== PLAN PREVIO SIN PARAR BASALT ====="
PLAN=$(pct exec 270 -- /opt/skynet/mineru/bin/python "$APP" --plan "$@")
printf '%s\n' "$PLAN"
if grep -q '^PENDING_DOCS=0 ' <<< "$PLAN"; then exit 0; fi
pct exec 250 -- systemctl is-active --quiet "$SERVICE"
health
pct exec 270 -- ls -l /dev/nvidia0 /dev/nvidiactl /dev/nvidia-uvm /dev/dri/renderD129 /dev/dri/card2
VULKAN=$(pct exec 270 -- env VK_DRIVER_FILES=/usr/share/vulkan/icd.d/nvidia_icd.json vulkaninfo --summary 2>&1)
printf '%s\n' "$VULKAN"
grep -q 'PHYSICAL_DEVICE_TYPE_DISCRETE_GPU' <<< "$VULKAN"
grep -q 'NVIDIA GeForce RTX 4060 Ti' <<< "$VULKAN"

echo "===== VENTANA GPU ====="
RESTORE=1
pct exec 250 -- systemctl stop "$SERVICE"
for i in {1..30}; do
    used=$(gpu_used)
    if [[ "$used" =~ ^[0-9]+$ ]] && (( used <= 1024 )); then break; fi
    sleep 2
done
used=$(gpu_used)
[[ "$used" =~ ^[0-9]+$ ]] && (( used <= 1024 ))
pct exec 270 -- /opt/skynet/mineru/bin/python "$APP" "$@"

