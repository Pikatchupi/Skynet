#!/usr/bin/env bash
# MEDIA01-C/E. Recuperación por lectura CT253, no modifica SKYDEV.
set -Eeuo pipefail
[[ ${1:-} == --apply ]] || { echo "Uso: $0 --apply"; exit 2; }
[[ $(hostname -s) == prxsky1 ]]
pct config 275 | grep -Fx 'hostname: skynet-media'
pct config 253 | grep -Fx 'hostname: skydev-vision'
BASE=/opt/modelos/lfm
MODEL=LFM2.5-VL-3B-Q4_K_M.gguf
PROJ=mmproj-LFM2.5-VL-3B-Q8_0.gguf
HASHES='2436cf4bbac9a16e5dfc7799a140e583c2bc15958f4b24a391f8a8b10ecb8884  LFM2.5-VL-3B-Q4_K_M.gguf
ecbbe7097f696dba67172738d79c9f01132cdb6c0b457606315e268df3d67e64  mmproj-LFM2.5-VL-3B-Q8_0.gguf'
printf '%s\n' "$HASHES" | pct exec 253 -- bash -c 'cd /opt/modelos/lfm && sha256sum -c -'
pct exec 275 -- bash -s <<'CT'
set -Eeuo pipefail
[[ ! -e /opt/llama.cpp && ! -e /etc/systemd/system/vision-lfm.service ]]
apt-get update
DEBIAN_FRONTEND=noninteractive apt-get install -y ca-certificates curl git build-essential cmake pkg-config libopenblas-dev libssl-dev python3 python3-venv python3-pip
git clone https://github.com/ggml-org/llama.cpp.git /opt/llama.cpp
cd /opt/llama.cpp
git checkout --detach 7e960f40fb0bd2eede76406f807d6bc3f7aa339c
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DGGML_NATIVE=ON -DGGML_CPU=ON -DGGML_BLAS=ON -DGGML_BLAS_VENDOR=OpenBLAS -DGGML_CUDA=OFF -DGGML_OPENMP=ON -DLLAMA_OPENSSL=ON -DLLAMA_BUILD_SERVER=ON -DLLAMA_BUILD_UI=OFF
cmake --build build --target llama-server -j6
build/bin/llama-server --version
install -d /opt/modelos/lfm
CT
pct exec 253 -- tar -C "$BASE" -cf - "$MODEL" "$PROJ" | pct exec 275 -- tar -C "$BASE" -xf -
printf '%s\n' "$HASHES" | pct exec 275 -- bash -c 'cd /opt/modelos/lfm && sha256sum -c -'
pct exec 275 -- bash -s <<'CT'
set -Eeuo pipefail
cat > /etc/systemd/system/vision-lfm.service <<'UNIT'
[Unit]
Description=LFM2.5-VL Vision Server (llama.cpp)
After=network-online.target
Wants=network-online.target
[Service]
Type=simple
ExecStart=/opt/llama.cpp/build/bin/llama-server -m /opt/modelos/lfm/LFM2.5-VL-3B-Q4_K_M.gguf --mmproj /opt/modelos/lfm/mmproj-LFM2.5-VL-3B-Q8_0.gguf --host 0.0.0.0 --port 8080 -c 8192 -t 6 -ngl 0 --no-mmproj-offload
Restart=on-failure
RestartSec=10
TimeoutStopSec=30
[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl enable --now vision-lfm.service
for i in $(seq 1 60); do
  if curl -fsS --max-time 3 http://127.0.0.1:8080/health; then break; fi
  sleep 2
done
curl -fsS http://127.0.0.1:8080/health | python3 -c 'import json,sys;assert json.load(sys.stdin)["status"]=="ok"'
curl -fsS http://127.0.0.1:8080/v1/models | python3 -c 'import sys,json;assert any(m["id"]=="/opt/modelos/lfm/LFM2.5-VL-3B-Q4_K_M.gguf" for m in json.load(sys.stdin)["data"])'
systemctl is-active vision-lfm.service
CT
curl -fsS http://skynet-media.pika.com.es:8080/health
echo VISION_SERVICE_OK
