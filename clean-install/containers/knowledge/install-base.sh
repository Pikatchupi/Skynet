#!/bin/bash
set -Eeuo pipefail
export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin

[[ "$(hostname -s)" == skynet-knowledge ]]
[[ "$(dpkg --print-architecture)" == amd64 ]]
mountpoint -q /var/lib/skynet/knowledge

for i in {1..30}; do
    if ip route show default | grep -q '^default' &&
       getent ahostsv4 deb.debian.org >/dev/null; then
        break
    fi
    sleep 2
done
ip route show default | grep -q '^default'
getent ahostsv4 deb.debian.org >/dev/null

export DEBIAN_FRONTEND=noninteractive
export UV_PYTHON_INSTALL_DIR=/opt/skynet/python

install -d /var/log/skynet /opt/skynet /var/lib/skynet/knowledge/install-manifest
exec > >(tee -a /var/log/skynet/install-base.log) 2>&1
trap 'echo "ERROR: linea $LINENO"; exit 1' ERR

echo "===== DEBIAN Y PACK BASE ====="
apt-get update
apt-get -y upgrade
apt-get install -y --no-install-recommends \
    ca-certificates curl wget git jq unzip zip xz-utils zstd rsync patch \
    file procps iproute2 iputils-ping dnsutils less vim poppler-utils

# Sin SSH entrante hasta provisionar identidad y claves autorizadas.
for unit in ssh.service ssh.socket; do
    if systemctl cat "$unit" >/dev/null 2>&1; then
        systemctl disable --now "$unit"
    fi
done

echo "===== NODE 24.24.0 ====="
TMP=$(mktemp -d)
trap 'rm -rf -- "$TMP"' EXIT
cd "$TMP"
NODE=node-v24.24.0-linux-x64.tar.xz
URL=https://nodejs.org/dist/v24.24.0
curl -fLSs --retry 3 "$URL/$NODE" -o "$NODE"
curl -fLSs --retry 3 "$URL/SHASUMS256.txt" -o SHASUMS256.txt
awk -v f="$NODE" '$2==f {print $1 "  " f}' SHASUMS256.txt | sha256sum -c -
sha256sum "$NODE" > /var/lib/skynet/knowledge/install-manifest/runtime-downloads.sha256
tar -xJf "$NODE" -C /opt/skynet
for cmd in node npm npx; do
    ln -sfn "/opt/skynet/node-v24.24.0-linux-x64/bin/$cmd" "/usr/local/bin/$cmd"
done
test "$(node -v)" = v24.24.0

echo "===== UV 0.13.15 ====="
UV=uv-x86_64-unknown-linux-gnu.tar.gz
URL=https://github.com/astral-sh/uv/releases/download/0.13.15
curl -fLSs --retry 3 "$URL/$UV" -o "$UV"
curl -fLSs --retry 3 "$URL/$UV.sha256" -o "$UV.sha256"
awk -v f="$UV" 'NR==1 {print $1 "  " f}' "$UV.sha256" | sha256sum -c -
sha256sum "$UV" >> /var/lib/skynet/knowledge/install-manifest/runtime-downloads.sha256
tar -xzf "$UV"
install -m 0755 uv-x86_64-unknown-linux-gnu/uv /usr/local/bin/uv
install -m 0755 uv-x86_64-unknown-linux-gnu/uvx /usr/local/bin/uvx
test "$(uv --version | awk '{print $2}')" = 0.13.15

echo "===== PYTHON 3.12.16 ====="
uv python install 3.12.16
PY=$(uv python find 3.12.16)
test "$("$PY" --version)" = "Python 3.12.16"

echo "===== MANIFIESTO Y VERIFICACION ====="
M=/var/lib/skynet/knowledge/install-manifest
apt-mark showmanual > "$M/apt-manual.txt"
dpkg-query -W -f='${Package}\t${Version}\n' > "$M/debian-packages.tsv"
printf 'node=%s\nnpm=%s\nuv=%s\npython=%s\npython_path=%s\n' \
    "$(node -v)" "$(npm -v)" "$(uv --version)" "$("$PY" --version)" "$PY" |
    tee "$M/runtime-versions.txt"
for cmd in vim pdfinfo pdftotext pdftoppm jq rsync flock sha256sum; do
    command -v "$cmd"
done
df -h / /var/lib/skynet/knowledge
ss -lnt
echo "===== BASE OK ====="
