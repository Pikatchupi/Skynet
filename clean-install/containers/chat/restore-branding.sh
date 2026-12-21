#!/usr/bin/env bash
# CHAT01-G9: ejecutar el script original del host, no una copia inventada.
set -Eeuo pipefail
[[ ${1:-} == --apply ]] || { echo "Uso: $0 --apply"; exit 2; }
[[ $(hostname -s) == prxsky1 ]]
pct config 276 | grep -Fx 'hostname: skynet-chat'
DIR=/root/skynet-deployment/branding
cd "$DIR"
sha256sum -c SHA256SUMS
pct exec 276 -- bash -s <<'CT'
set -Eeuo pipefail
P=$(/opt/open-webui-venv/bin/python -c 'import open_webui,pathlib;print(pathlib.Path(open_webui.__file__).parent)')
test -d "$P/static"
test -d "$P/frontend/static"
grep -q '/static/loader.js' "$P/frontend/index.html"
CT
./restore-branding.sh 276
for name in loader.js skynet-splash.gif skynet-avatar.png; do
  expected=$(sha256sum "$name" | cut -d' ' -f1)
  actual=$(pct exec 276 -- curl -fsS "http://127.0.0.1:8080/static/$name" | sha256sum | cut -d' ' -f1)
  [[ $expected == "$actual" ]]
  echo "$name SHA256_OK"
done
pct exec 276 -- systemctl is-active open-webui.service
pct exec 276 -- curl -fsS http://127.0.0.1:8080/health
echo CHAT01_G9_OK
