#!/bin/bash
(
set -Eeuo pipefail
trap 'stty echo </dev/tty 2>/dev/null || true' EXIT
[[ "$(hostname -s)" == prxsky1 ]]
pct config 271 | grep -Fx 'hostname: skynet-office'
pct config 271 | grep -F 'ip=192.168.0.177/24'
pct status 260 | grep -Fx 'status: running'

pct exec 271 -- bash -s <<'SH'
set -Eeuo pipefail
V=/opt/skynet-office/venv
echo "===== PATH OFIMATICO NATIVO ====="
for p in /opt /opt/skynet-office "$V" "$V/bin"; do
    test "$(stat -c '%u' "$p")" = 0
    for u in offa2026 offb2026; do
        if sudo -u "$u" -- test -w "$p"; then exit 90; fi
    done
done
test -z "$(find "$V" \( -type d -o -type f \) \( ! -user root -o -perm /022 \) -print -quit)"
F=/etc/sudoers.d/90-skynet-office-path
test ! -e "$F"
T=$(mktemp)
trap 'rm -f -- "$T"' EXIT
printf '%s\n' 'Defaults:root secure_path="/opt/skynet-office/venv/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"' > "$T"
chmod 0440 "$T"
visudo -cf "$T"
install -o root -g root -m 0440 "$T" "$F"
if ! visudo -c; then rm -f -- "$F"; exit 91; fi

echo "===== CHECK API NATIVO ====="
M=/var/lib/skynet/office/install-manifest
cat > "$M/check-api.py" <<'PY'
import json,sys,urllib.request,urllib.error
from pathlib import Path
base=sys.argv[1]
key=next(s.split("=",1)[1] for s in Path("/etc/open-terminal/service.env").read_text().splitlines() if s.startswith("OPEN_TERMINAL_API_KEY="))
for value in (None,"invalid-test"):
    req=urllib.request.Request(base+"/files/list",headers={} if value is None else {"Authorization":"Bearer "+value})
    try:
        with urllib.request.urlopen(req,timeout=10) as r: code=r.status
    except urllib.error.HTTPError as e: code=e.code
    assert code==401,code
for user in ("offa2026-test","offb2026-test"):
    cmd="python3 -c 'import sys,os,docx,openpyxl,pptx,pypdf; assert os.getuid()!=0; assert sys.executable.startswith(\"/opt/skynet-office/venv/\"); assert \"OPEN_TERMINAL_API_KEY\" not in os.environ; print(sys.executable)'"
    req=urllib.request.Request(base+"/execute?wait=30",data=json.dumps({"command":cmd}).encode(),headers={"Authorization":"Bearer "+key,"X-User-Id":user,"Content-Type":"application/json"})
    with urllib.request.urlopen(req,timeout=40) as r: res=json.load(r)
    out="".join(x["data"] for x in res.get("output",[]))
    assert res["exit_code"]==0,(user,res["exit_code"])
    print(user,out.strip())
print("API_PATH_AUTH_OK")
PY
chmod 0700 "$M/check-api.py"
python3 "$M/check-api.py" http://127.0.0.1:8000

echo "===== PUBLICAR SOLO IP LAN ====="
D=/etc/systemd/system/open-terminal.service.d
install -d -m 0755 "$D"
test ! -e "$D/90-lan.conf"
cat > "$D/90-lan.conf" <<'UNIT'
[Service]
ExecStart=
ExecStart=/opt/open-terminal/venv/bin/open-terminal run --host 192.168.0.177 --port 8000
UNIT
systemctl daemon-reload
systemd-analyze verify open-terminal.service
systemctl restart open-terminal.service
for i in {1..30}; do
    if ss -H -ltn 'sport = :8000' | grep -q '192.168.0.177:8000'; then break; fi
    sleep 2
done
systemctl is-active open-terminal.service
ss -lntp 'sport = :8000'
test -z "$(ss -H -ltn 'sport = :22')"
python3 "$M/check-api.py" http://192.168.0.177:8000
SH

echo "===== CONECTIVIDAD SIN TOKEN DESDE CONSUMIDORES ====="
for CT in 251 257; do
    pct exec "$CT" -- bash -ec '
      [[ "$(getent ahostsv4 skynet-office.pika.com.es | awk "{print \$1}" | sort -u)" == 192.168.0.177 ]]
      rc=$(curl --noproxy "*" -sS --max-time 10 -o /dev/null -w "%{http_code}" http://skynet-office.pika.com.es:8000/files/list)
      echo "HTTP=$rc"
      test "$rc" = 401
    '
done

echo "===== REINICIO EXCLUSIVO CT271 ====="
pct reboot 271
for i in {1..45}; do
    if pct exec 271 -- systemctl is-active --quiet open-terminal.service 2>/dev/null; then break; fi
    sleep 2
done
pct exec 271 -- systemctl is-active open-terminal.service
pct exec 271 -- python3 /var/lib/skynet/office/install-manifest/check-api.py http://192.168.0.177:8000
pct exec 271 -- bash -ec 'test -z "$(ss -H -ltn "sport = :22")"'
pct set 271 --onboot 1
pct snapshot 271 office-ready --description "Office native, LAN auth and reboot verified"
pct listsnapshot 271
pct status 260
pct status 271
echo "OFFICE_READY_OK"
)
