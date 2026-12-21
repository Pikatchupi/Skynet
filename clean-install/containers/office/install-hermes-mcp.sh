#!/usr/bin/env bash
# OFFICE02: instalación dedicada, reconstruida desde unidad/configuración validada.
set -Eeuo pipefail
[[ ${1:-} == --apply ]] || { echo "Uso: $0 --apply"; exit 2; }
[[ $(hostname -s) == prxsky1 ]]
pct config 271 | grep -Fx 'hostname: skynet-office'
pct exec 271 -- bash -s <<'CT'
set -Eeuo pipefail
[[ ! -e /etc/open-terminal/hermes-mcp.env && ! -e /etc/systemd/system/open-terminal-mcp.service ]]
systemctl is-active open-terminal.service
REST_PID=$(systemctl show open-terminal.service -p MainPID --value)
REST_HASH=$(sha256sum /etc/open-terminal/service.env)
umask 022
/opt/open-terminal/venv/bin/pip install 'open-terminal[mcp]==0.19.2'
/opt/open-terminal/venv/bin/pip check
getent passwd herminio >/dev/null || useradd --create-home --user-group --shell /bin/bash herminio
install -d -o herminio -g herminio -m 0700 /home/herminio
runuser -u herminio -- bash -c 'cd "$HOME" && /opt/skynet-office/venv/bin/python -c "import docx,openpyxl,pptx,reportlab"'
umask 077
python3 - <<'PY'
from pathlib import Path
import secrets
p=Path("/etc/open-terminal/hermes-mcp.env")
p.write_text("OPEN_TERMINAL_API_KEY="+secrets.token_hex(32)+"""
OPEN_TERMINAL_MULTI_USER=false
OPEN_TERMINAL_FILE_BROWSER_ROOT=home
OPEN_TERMINAL_ENABLE_BROWSER=false
OPEN_TERMINAL_ENABLE_DESKTOP=false
OPEN_TERMINAL_ENABLE_AGENTS=false
OPEN_TERMINAL_ISOLATED=true
""")
p.chmod(0o600)
PY
cat > /etc/systemd/system/open-terminal-mcp.service <<'UNIT'
[Unit]
Description=Skynet Office - Hermes native MCP
After=network-online.target
Wants=network-online.target
[Service]
Type=simple
User=herminio
Group=herminio
WorkingDirectory=/home/herminio
Environment=HOME=/home/herminio
Environment=USER=herminio
Environment=LOGNAME=herminio
Environment=PATH=/opt/skynet-office/venv/bin:/usr/local/bin:/usr/bin:/bin
EnvironmentFile=/etc/open-terminal/hermes-mcp.env
ExecStart=/opt/open-terminal/venv/bin/open-terminal mcp --transport streamable-http --host 192.168.0.166 --port 8001 --cwd /home/herminio
Restart=on-failure
RestartSec=5
TimeoutStopSec=30
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=read-only
ReadWritePaths=/home/herminio
UMask=0077
[Install]
WantedBy=multi-user.target
UNIT
chmod 0644 /etc/systemd/system/open-terminal-mcp.service
systemctl daemon-reload
systemctl enable --now open-terminal-mcp.service
python3 - <<'PY'
import urllib.request,urllib.error,json,time
from pathlib import Path
url="http://192.168.0.166:8001/mcp"
token=next(x.split("=",1)[1] for x in Path("/etc/open-terminal/hermes-mcp.env").read_text().splitlines() if x.startswith("OPEN_TERMINAL_API_KEY="))
payload=json.dumps({"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"skynet-smoke","version":"1"}}}).encode()
def status(k=None):
    h={"Content-Type":"application/json","Accept":"application/json, text/event-stream"}
    if k:h["Authorization"]="Bearer "+k
    try:
        with urllib.request.urlopen(urllib.request.Request(url,data=payload,headers=h),timeout=10) as r:return r.status
    except urllib.error.HTTPError as ex:return ex.code
for i in range(30):
    try:
        if status()==401:break
    except OSError:pass
    time.sleep(1)
assert status()==401 and status("invalid")==401 and status(token)==200
print("OFFICE_MCP_AUTH_OK")
PY
systemctl is-active open-terminal.service open-terminal-mcp.service
[[ $(systemctl show open-terminal.service -p MainPID --value) == "$REST_PID" ]]
[[ $(sha256sum /etc/open-terminal/service.env) == "$REST_HASH" ]]
echo OFFICE02_MCP_OK
CT
