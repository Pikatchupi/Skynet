#!/bin/bash
# CI-03 Office: CT271 ONLY, no consumers or GPU.
(
set -Eeuo pipefail
trap 'stty echo </dev/tty 2>/dev/null || true' EXIT
[[ "$(hostname -s)" == prxsky1 ]]
pct config 271 | grep -Fx 'hostname: skynet-office'
pct config 271 | grep -Fx 'unprivileged: 1'
pct config 271 | grep -F 'ip=192.168.0.177/24'
pct status 260 | grep -Fx 'status: running'

M=/var/lib/skynet/office/install-manifest
T=$(mktemp -d)
trap 'rm -rf -- "$T"; stty echo </dev/tty 2>/dev/null || true' EXIT

echo "===== RECUPERAR PINS, SIN COPIAR VENVS ====="
pct exec 260 -- /opt/open-terminal/venv/bin/python -m pip --disable-pip-version-check list --format=freeze |
    LC_ALL=C sort > "$T/requirements-open-terminal.txt"
pct exec 260 -- /opt/skynet-office/venv/bin/python -m pip --disable-pip-version-check list --format=freeze |
    LC_ALL=C sort > "$T/requirements-office.txt"
(
    cd "$T"
    printf '%s  %s\n' \
        '75343f7344665b382902059f6dfa8071a9a01d09aafca5a6ed571f3c8cca1d11' requirements-open-terminal.txt \
        '15fec9f0666b871660053864d74553ef63ef74be487bd9e0e728ab30ece0505d' requirements-office.txt |
        sha256sum -c -
)
pct push 271 "$T/requirements-open-terminal.txt" "$M/requirements-open-terminal.txt"
pct push 271 "$T/requirements-office.txt" "$M/requirements-office.txt"

echo "===== CERRAR SSH DE CT271 ====="
pct exec 271 -- bash -ec '
systemctl mask --now ssh.service ssh.socket
test -z "$(ss -H -ltn "sport = :22")"
'

echo "===== SNAPSHOT BASE ====="
pct snapshot 271 clean-base --description "Debian 13, LibreOffice/Poppler baseline, SSH disabled"

echo "===== ENTORNOS NATIVOS Y SERVICIO ====="
pct exec 271 -- bash -s <<'SH'
set -Eeuo pipefail
[[ "$(hostname -s)" == skynet-office ]]
[[ "$(python3 --version)" == "Python 3.13.5" ]]
export DEBIAN_FRONTEND=noninteractive PIP_DISABLE_PIP_VERSION_CHECK=1
M=/var/lib/skynet/office/install-manifest
apt-get install -y --no-install-recommends sudo
test -z "$(ss -H -ltn 'sport = :22')"

for item in open-terminal skynet-office; do
    case "$item" in
      open-terminal) suffix=open-terminal ;;
      skynet-office) suffix=office ;;
    esac
    V="/opt/$item/venv"
    test ! -e "$V"
    python3 -m venv "$V"
    "$V/bin/python" -m pip install --no-deps -r "$M/requirements-$suffix.txt"
    "$V/bin/python" -m pip check
    "$V/bin/python" -m pip list --format=freeze | LC_ALL=C sort > "$M/installed-$suffix.txt"
    diff -u "$M/requirements-$suffix.txt" "$M/installed-$suffix.txt"
done

/opt/skynet-office/venv/bin/python -c 'import docx,openpyxl,pptx,pypdf,reportlab,pandas,matplotlib,PIL; print("OFFICE_IMPORTS_OK")'

install -d -m 0700 /etc/open-terminal
python3 - <<'PY'
import os,secrets
p="/etc/open-terminal/service.env"
fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
with os.fdopen(fd,"w") as f:
    f.write("OPEN_TERMINAL_API_KEY="+secrets.token_urlsafe(48)+"\n")
    f.write("OPEN_TERMINAL_MULTI_USER=true\n")
    f.write("OPEN_TERMINAL_FILE_BROWSER_ROOT=home\n")
    f.write("OPEN_TERMINAL_ENABLE_BROWSER=false\n")
    f.write("OPEN_TERMINAL_ENABLE_DESKTOP=false\n")
    f.write("OPEN_TERMINAL_ENABLE_AGENTS=false\n")
PY

cat > /etc/systemd/system/open-terminal.service <<'UNIT'
[Unit]
Description=Skynet Office - Open Terminal
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=root
EnvironmentFile=/etc/open-terminal/service.env
Environment=PATH=/opt/skynet-office/venv/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
WorkingDirectory=/opt/open-terminal
ExecStart=/opt/open-terminal/venv/bin/open-terminal run --host 127.0.0.1 --port 8000
Restart=on-failure
RestartSec=3
UMask=0077

[Install]
WantedBy=multi-user.target
UNIT

systemd-analyze verify /etc/systemd/system/open-terminal.service
systemctl daemon-reload
systemctl enable --now open-terminal.service

for i in {1..30}; do
    if ss -H -ltn 'sport = :8000' | grep -q '127.0.0.1:8000'; then break; fi
    sleep 2
done
systemctl is-active open-terminal.service
systemctl is-enabled open-terminal.service
stat -c '%a %U:%G %n' /etc/open-terminal/service.env
ss -lntp 'sport = :8000'
test -z "$(ss -H -ltn 'sport = :22')"

echo "===== AUTH Y DISCOVERY NATIVOS ====="
python3 - <<'PY'
import json,urllib.request,urllib.error
from pathlib import Path
key=next(s.split("=",1)[1] for s in Path("/etc/open-terminal/service.env").read_text().splitlines() if s.startswith("OPEN_TERMINAL_API_KEY="))
base="http://127.0.0.1:8000"
for label,auth in [("none",None),("invalid","invalid-control")]:
    req=urllib.request.Request(base+"/files/list",headers={} if auth is None else {"Authorization":"Bearer "+auth})
    try:
        with urllib.request.urlopen(req,timeout=10) as r: code=r.status
    except urllib.error.HTTPError as e: code=e.code
    print(label,code)
    if code not in (401,403): raise SystemExit("Unexpected auth result")
req=urllib.request.Request(base+"/openapi.json",headers={"Authorization":"Bearer "+key})
with urllib.request.urlopen(req,timeout=10) as r: schema=json.load(r)
print("API version:",schema.get("info",{}).get("version"))
for path,methods in schema.get("paths",{}).items():
    if any(w in path for w in ("execute","command","files/list","info","health")):
        print(path,",".join(methods))
PY
echo "OFFICE_RUNTIME_OK"
SH
pct status 260
pct status 271
)
