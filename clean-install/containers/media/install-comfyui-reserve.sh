#!/usr/bin/env bash
# MEDIA01-D: CPU únicamente, smoke y reserva detenida.
set -Eeuo pipefail
[[ ${1:-} == --apply ]] || { echo "Uso: $0 --apply"; exit 2; }
[[ $(hostname -s) == prxsky1 ]]
pct config 275 | grep -Fx 'hostname: skynet-media'
pct exec 275 -- bash -s <<'CT'
set -Eeuo pipefail
[[ ! -e /opt/ComfyUI && ! -e /etc/systemd/system/comfyui.service ]]
mountpoint -q /opt/comfyui-models
git clone --depth 1 --branch v0.49.0 https://github.com/comfyanonymous/ComfyUI.git /opt/ComfyUI
cd /opt/ComfyUI
[[ $(git rev-parse HEAD) == 81ede5430d11d1b4020e8bf0d84fbf990896696e ]]
python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install torch==2.16.0 torchvision==0.29.2 torchaudio==2.11.1 --index-url https://download.pytorch.org/whl/cpu
.venv/bin/pip install -r requirements.txt
.venv/bin/pip check
.venv/bin/python -c 'import torch; assert torch.__version__=="2.16.0+cpu" and not torch.cuda.is_available()'
getent passwd comfyui >/dev/null || useradd --system --user-group --home-dir /opt/ComfyUI --shell /usr/sbin/nologin comfyui
for name in output user input temp; do install -d -o comfyui -g comfyui "/opt/ComfyUI/$name"; done
for name in diffusion_models text_encoders vae; do install -d "/opt/comfyui-models/$name"; done
cat > extra_model_paths.yaml <<'YAML'
comfyui_models:
    base_path: /opt/comfyui-models
    diffusion_models: diffusion_models
    text_encoders: text_encoders
    vae: vae
YAML
cat > /etc/systemd/system/comfyui.service <<'UNIT'
[Unit]
Description=ComfyUI (SKYNET CPU-only reserve)
After=network-online.target
Wants=network-online.target
[Service]
Type=simple
User=comfyui
Group=comfyui
WorkingDirectory=/opt/ComfyUI
ExecStart=/opt/ComfyUI/.venv/bin/python main.py --cpu --listen 127.0.0.1 --port 8188
Restart=on-failure
NoNewPrivileges=true
ProtectSystem=full
ProtectHome=true
PrivateTmp=true
ReadWritePaths=/opt/ComfyUI/output /opt/ComfyUI/user /opt/ComfyUI/input /opt/ComfyUI/temp
[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl start comfyui.service
trap 'systemctl disable --now comfyui.service' EXIT
for i in $(seq 1 60); do
  if curl -fsS --max-time 3 http://127.0.0.1:8188/system_stats >/dev/null; then break; fi
  sleep 2
done
curl -fsS http://127.0.0.1:8188/system_stats | python3 -c 'import json,sys; x=json.load(sys.stdin);assert x["system"]["comfyui_version"]=="0.49.0";assert all(d["type"]=="cpu" for d in x["devices"])'
curl -fsS http://127.0.0.1:8188/object_info | python3 -c 'import json,sys;x=json.load(sys.stdin);assert len(x)>0;print("NODES:",len(x))'
curl -fsS http://127.0.0.1:8080/health
systemctl disable --now comfyui.service
trap - EXIT
[[ $(systemctl is-active comfyui.service || true) == inactive ]]
[[ $(systemctl is-enabled comfyui.service || true) == disabled ]]
echo COMFYUI_CPU_RESERVE_OK
CT
