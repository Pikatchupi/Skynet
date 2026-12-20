#!/bin/bash
# Oficina CI-03: ejecutar únicamente en prxsky1 tras reservar IPAM/DNS.
(
set -Eeuo pipefail
trap 'stty echo </dev/tty 2>/dev/null || true' EXIT

[[ "$(hostname -s)" == prxsky1 ]]
CT=271
IP=192.168.0.177
FQDN=skynet-office.pika.com.es

echo "===== GATES DE APROVISIONAMIENTO ====="
pvesh get /cluster/resources --type vm --output-format json |
    python3 -c 'import json,sys; assert not any(str(x.get("vmid"))=="271" for x in json.load(sys.stdin)), "CTID ocupado"'
[[ "$(getent ahostsv4 "$FQDN" | awk '{print $1}' | sort -u)" == "$IP" ]]
pvesh get /pools/SKYNET-LAB >/dev/null
pct status 260 | grep -Fx 'status: running'

echo "===== CREAR CT271 ====="
pct create "$CT" local:vztmpl/debian-13-standard_13.6-1_amd64.tar.zst \
    --hostname skynet-office --ostype debian \
    --unprivileged 1 --features nesting=1 \
    --cores 4 --memory 8192 --swap 512 \
    --rootfs tank-sata03:32 --pool SKYNET-LAB \
    --net0 "name=eth0,bridge=vmbr0,ip=$IP/24,gw=192.168.0.254,type=veth" \
    --nameserver 192.168.0.254 --onboot 0

pct start "$CT"

echo "===== BASE Y APT OFIMATICO ====="
pct exec "$CT" -- bash -s <<'SH'
set -Eeuo pipefail
[[ "$(hostname -s)" == skynet-office ]]
export DEBIAN_FRONTEND=noninteractive

for unit in ssh.service ssh.socket; do
    if systemctl cat "$unit" >/dev/null 2>&1; then
        systemctl disable --now "$unit"
    fi
done

for i in {1..30}; do
    if ip -4 addr show eth0 | grep -Fq '192.168.0.177/24' &&
       ip route show default | grep -q '^default' &&
       getent ahostsv4 deb.debian.org >/dev/null; then
        break
    fi
    sleep 2
done
ip -4 addr show eth0 | grep -F '192.168.0.177/24'
getent ahostsv4 deb.debian.org >/dev/null

apt-get update
apt-get -y upgrade
apt-get install -y --no-install-recommends \
    ca-certificates curl wget git jq unzip zip xz-utils zstd rsync patch \
    file procps iproute2 iputils-ping dnsutils less vim python3 python3-venv

[[ "$(python3 --version)" == "Python 3.13.5" ]]
LO='4:26.8.3.1-0+deb13u1'
apt-get install -y --no-install-recommends \
    "libreoffice-core=$LO" "libreoffice-common=$LO" \
    "libreoffice-writer=$LO" "libreoffice-calc=$LO" \
    "libreoffice-impress=$LO" "libreoffice-draw=$LO" \
    poppler-utils=25.03.0-5+deb13u4 \
    fonts-dejavu=2.37-8 fonts-liberation=1:2.1.5-3

echo "===== VERSIONES EFECTIVAS ====="
python3 --version
libreoffice --version
pdftoppm -v 2>&1
M=/var/lib/skynet/office/install-manifest
install -d -m 0755 "$M"
dpkg-query -W -f='${Package}\t${Version}\n' > "$M/debian-packages.tsv"
apt-mark showmanual > "$M/apt-manual.txt"
df -h /
ss -lnt
echo "OFFICE_BASE_OK"
SH

echo "===== ESTADO FINAL ====="
pct status "$CT"
pct status 260
pct config "$CT" | grep -E '^(hostname|cores|memory|swap|rootfs|net0|unprivileged|features|onboot):'
)
