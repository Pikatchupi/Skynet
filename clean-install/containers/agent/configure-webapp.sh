#!/usr/bin/env bash
# WEBAPP01: credencial interactiva. No introducir contraseñas en los argumentos.
set -Eeuo pipefail
[[ ${1:-} == --apply ]] || { echo "Uso: $0 --apply"; exit 2; }
[[ $(hostname -s) == prxsky1 ]]
pct config 274 | grep -Fx 'hostname: skynet-agent'
pct exec 274 -- bash -c 'umask 077; cp -a /home/hermes/.hermes/config.yaml /home/hermes/.hermes/config.yaml.pre-webapp-$(date +%Y%m%d-%H%M%S)'
h() { pct exec 274 -- runuser -u hermes -- env HOME=/home/hermes HERMES_HOME=/home/hermes/.hermes PATH=/home/hermes/.local/bin:/usr/local/bin:/usr/bin:/bin hermes "$@"; }
h webapp password
h webapp --host 192.168.0.163 --port 9120 --no-open
h config set webapp.public_url https://hermes.pika.com.es
[[ $(h config get webapp.public_url) == https://hermes.pika.com.es ]]
pct exec 274 -- systemctl restart hermes-gateway-7944f2ae.service
pct exec 274 -- systemctl is-active hermes-gateway-7944f2ae.service
h webapp --status
for i in $(seq 1 30); do
  code=$(curl -s -o /dev/null --max-time 3 -w '%{http_code}' http://192.168.0.163:9120/ || true)
  [[ $code == 302 ]] && break
  sleep 2
done
[[ $code == 302 ]]
echo WEBAPP_NATIVE_AUTH_GATE_OK
echo 'NPM manual: hermes.pika.com.es -> http://192.168.0.163:9120; WebSocket/HTTPS/ACL LAN; verificar login real.'
