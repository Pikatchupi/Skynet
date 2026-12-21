#!/usr/bin/env bash
# CHAT01-F6: native HTTP sidecar of existing DonSeTch, no stdio changes.
set -Eeuo pipefail
[[ ${1:-} == --apply ]] || { echo "Uso: $0 --apply"; exit 2; }
[[ $(hostname -s) == prxsky1 ]]
pct config 274 | grep -Fx 'hostname: skynet-agent'
pct exec 274 -- bash -s <<'CT'
set -Eeuo pipefail
umask 077
D=/opt/donsetch/v5.7.13/donsetch
[[ -x $D && ! -e /etc/systemd/system/donsetch-mcp.service && ! -e /etc/donsetch/mcp.env ]]
"$D" --version | grep -F '5.7.13'
GATEWAY=hermes-gateway-7944f2ae.service
systemctl is-active "$GATEWAY" donsetch-browser.service
getent passwd donsetch >/dev/null || useradd --system --user-group --home-dir /var/lib/donsetch-http --shell /usr/sbin/nologin donsetch
install -d -m 0700 -o donsetch -g donsetch /var/lib/donsetch-http
install -d -m 0700 /etc/donsetch
python3 - <<'PY'
from pathlib import Path
import secrets
p=Path("/etc/donsetch/mcp.env")
p.write_text("PATH=/usr/local/bin:/usr/bin:/bin\nDONSETCH_TRANSPORT__TOKEN="+secrets.token_hex(32)+"\nDONSETCH_TRANSPORT__TIMEOUT_SECS=300\n")
p.chmod(0o600)
PY
cat > /etc/systemd/system/donsetch-mcp.service <<'UNIT'
[Unit]
Description=DonSeTch native MCP HTTP server (SKYNET)
Wants=network-online.target
After=network-online.target
[Service]
Type=simple
User=donsetch
Group=donsetch
WorkingDirectory=/var/lib/donsetch-http
Environment=HOME=/var/lib/donsetch-http
EnvironmentFile=/etc/donsetch/mcp.env
ExecStart=/opt/donsetch/v5.7.13/donsetch mcp --http --host 192.168.0.163 --port 8765
Restart=on-failure
RestartSec=5
TimeoutStopSec=30
UMask=0077
[Install]
WantedBy=multi-user.target
UNIT
chmod 0644 /etc/systemd/system/donsetch-mcp.service
systemctl daemon-reload
systemctl enable --now donsetch-mcp.service
python3 - <<'PY'
import urllib.request,urllib.error,json,time
from pathlib import Path
url="http://192.168.0.163:8765/mcp"
token=next(x.split("=",1)[1] for x in Path("/etc/donsetch/mcp.env").read_text().splitlines() if x.startswith("DONSETCH_TRANSPORT__TOKEN="))
payload=json.dumps({"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"skynet-smoke","version":"1"}}}).encode()
def status(key=None):
    headers={"Content-Type":"application/json","Accept":"application/json, text/event-stream"}
    if key: headers["Authorization"]="Bearer "+key
    req=urllib.request.Request(url,data=payload,headers=headers)
    try:
        with urllib.request.urlopen(req,timeout=10) as r: return r.status
    except urllib.error.HTTPError as ex: return ex.code
for i in range(30):
    try:
        if status()==401: break
    except OSError: pass
    time.sleep(1)
assert status()==401
assert status(token)==200
print("DONSETCH_HTTP_AUTH_OK")
PY
systemctl is-active donsetch-mcp.service donsetch-browser.service "$GATEWAY"
CT
