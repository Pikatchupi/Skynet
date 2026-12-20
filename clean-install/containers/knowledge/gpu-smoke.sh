#!/bin/bash
# Ejecutar exclusivamente en prxsky1 durante una ventana autorizada.
set -Eeuo pipefail

[[ "$(hostname -s)" == prxsky1 ]]
pct config 270 | grep -Fxq 'hostname: skynet-knowledge'
SERVICE=skynet-inference-ada02.service
RESTORE=0
LOG=/root/skynet-knowledge-smoke.log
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
    echo "SMOKE_RC=$rc"
    exit "$rc"
}
trap cleanup EXIT
trap 'exit 143' TERM
trap 'exit 130' INT

echo "===== PRECHECK ====="
pct exec 250 -- systemctl is-active --quiet "$SERVICE"
health
pct exec 270 -- test -f /var/lib/skynet/knowledge/smoke/solaris_11.3_troubleshooting_E54840.pdf
pct exec 270 -- test -f /var/lib/skynet/knowledge/smoke/baseline-c04g.zip

echo "===== GPU EN CT270 ====="
if [[ "$(pct status 270)" == "status: running" ]]; then
    pct shutdown 270 --timeout 30
fi
pct set 270 \
    --dev0 /dev/nvidia0,mode=0666 \
    --dev1 /dev/nvidiactl,mode=0666 \
    --dev2 /dev/nvidia-uvm,mode=0666 \
    --dev3 /dev/nvidia-uvm-tools,mode=0666 \
    --dev4 /dev/nvidia-modeset,mode=0666 \
    --dev5 /dev/dri/renderD129,mode=0666 \
    --dev6 /dev/dri/card2,mode=0666
pct start 270
for i in {1..20}; do
    if pct exec 270 -- test -c /dev/nvidia0; then break; fi
    sleep 2
done
pct exec 270 -- ls -l /dev/nvidia0 /dev/nvidiactl /dev/nvidia-uvm /dev/dri/renderD129 /dev/dri/card2
pct exec 270 -- bash -c 'ldconfig -p | grep -q "libvulkan.so.1"'

echo "===== VULKAN PRECHECK (sin detener Basalt) ====="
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

echo "===== CONVERSION CANDIDATA ====="
pct exec 270 -- bash -s <<'INNER'
set -Eeuo pipefail
export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
export MINERU_CONFIG=/etc/skynet/knowledge/mineru-config.yaml
export MINERU_MODEL_ONNX_DEVICE=gpu
export VK_DRIVER_FILES=/usr/share/vulkan/icd.d/nvidia_icd.json
S=/var/lib/skynet/knowledge/smoke
R="$S/candidate-$(date +%Y%m%d-%H%M%S)"
mkdir "$R"
PDF="$S/solaris_11.3_troubleshooting_E54840.pdf"
echo "1d6b29bbe07108ad8a068c1f6bbb811ee512dc5105c80cd6730665dd87c3c123  $PDF" | sha256sum -c -
timeout --signal=TERM --kill-after=15s 600s \
    /opt/skynet/mineru/bin/mineru-kit parse "$PDF" \
    --tier advanced --ocr-mode txt --pages all \
    --format zip --output "$R/result.zip" 2>&1 | tee "$R/parse.log"
/opt/skynet/mineru/bin/python -m zipfile -t "$R/result.zip"
sha256sum "$R/result.zip"
echo "CANDIDATE ZIP OK: $R"
INNER
