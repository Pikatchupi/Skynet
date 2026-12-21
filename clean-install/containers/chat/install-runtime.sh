#!/usr/bin/env bash
# CHAT01-C/D — instalación nativa reconstruida desde versiones validadas.
# En prxsky1. No modifica CT257 ni ninguna GPU. Solo en CT276 limpio.
set -Eeuo pipefail
[[ ${1:-} == --apply ]] || { echo "Uso: $0 --apply"; exit 2; }
[[ $(hostname -s) == prxsky1 ]]
pct config 276 | grep -Fx 'hostname: skynet-chat'
pct exec 276 -- bash -s <<'CT'
set -Eeuo pipefail
umask 022
[[ $(hostname -s) == skynet-chat ]]
[[ ! -e /opt/open-webui-venv && ! -e /etc/open-webui/open-webui.env && ! -e /etc/systemd/system/open-webui.service ]]
apt-get update
DEBIAN_FRONTEND=noninteractive apt-get install -y ca-certificates curl python3 git
# Instalador oficial fijado; si no está accesible, restaurar uv 0.13.13 desde
# copia de artefactos, comprobar versión y continuar manualmente.
curl -fsSL https://astral.sh/uv/0.13.13/install.sh -o /tmp/skynet-uv-install.sh
env UV_INSTALL_DIR=/usr/local/bin sh /tmp/skynet-uv-install.sh
rm /tmp/skynet-uv-install.sh
export PATH=/usr/local/bin:/root/.local/bin:$PATH
[[ $(uv --version | awk '{print $2}') == 0.13.13 ]]
uv python install 3.12.16
uv venv --python 3.12.16 /opt/open-webui-venv
V=/opt/open-webui-venv
uv pip install --python "$V/bin/python" --index-url https://download.pytorch.org/whl/cpu 'torch==2.15.0'
uv pip install --python "$V/bin/python" 'open-webui==0.14.0' 'torch==2.15.0+cpu'
uv pip check --python "$V/bin/python"
"$V/bin/python" - <<'PY'
import importlib.metadata as m,sys,torch
assert sys.version_info[:3]==(3,12,16),sys.version
assert m.version("open-webui")=="0.14.0"
assert torch.__version__=="2.15.0+cpu" and not torch.cuda.is_available()
print("CHAT_RUNTIME_OK")
PY
install -d -m 0700 /etc/open-webui
install -d /opt/open-webui-data
umask 077
python3 - <<'PY'
from pathlib import Path
import secrets
p=Path("/etc/open-webui/open-webui.env")
p.write_text("""DATA_DIR=/opt/open-webui-data
WEBUI_AUTH=true
ENABLE_SIGNUP=true
DEFAULT_USER_ROLE=pending
ENABLE_OLLAMA_API=false
ENABLE_OPENAI_API=true
OPENAI_API_BASE_URL=http://skynet-inference.pika.com.es:8134/v1
OPENAI_API_KEY=skynet-local
ENABLE_OPENAI_API_PASSTHROUGH=false
WEBUI_SECRET_KEY="""+secrets.token_hex(32)+"\n")
p.chmod(0o600)
PY
umask 022
cat > /etc/systemd/system/open-webui.service <<'UNIT'
[Unit]
Description=Open WebUI - Skynet
After=network-online.target
Wants=network-online.target
[Service]
Type=simple
WorkingDirectory=/opt
EnvironmentFile=/etc/open-webui/open-webui.env
ExecStart=/opt/open-webui-venv/bin/open-webui serve --host 0.0.0.0 --port 8080
Restart=on-failure
[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl enable --now open-webui.service
for i in $(seq 1 90); do
  if curl -fsS --max-time 3 http://127.0.0.1:8080/health; then break; fi
  sleep 2
done
curl -fsS http://127.0.0.1:8080/health | python3 -c 'import json,sys; assert json.load(sys.stdin)["status"] is True'
systemctl is-active open-webui.service
curl -fsS http://skynet-inference.pika.com.es:8134/v1/models | python3 -c 'import sys,json; assert any(x["id"]=="qwen4-base" for x in json.load(sys.stdin)["data"])'
echo CHAT_SERVICE_OK
CT
echo "Crear primer administrador por la UI en LAN y deshabilitar registro después. No promover proxy todavía."
