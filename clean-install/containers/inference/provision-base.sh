#!/bin/bash
# CI-03 only. Requires operator-reserved .178 in IPAM/DNS. Never starts Basalt.
(
set -Eeuo pipefail
trap 'stty echo </dev/tty 2>/dev/null || true' EXIT
[[ "$(hostname -s)" == prxsky1 ]]
CT=272
IP=192.168.0.178
FQDN=skynet-inference.pika.com.es
T=$(mktemp -d)
trap 'rm -rf -- "$T"; stty echo </dev/tty 2>/dev/null || true' EXIT

echo "===== PREFLIGHT ====="
free -h
zpool list tank-sata01 tank-lexar
pct status 250 | grep -Fx 'status: running'
pct config 250 | grep -E '^(hostname|cores|memory|swap|rootfs|mp[0-9]+|dev[0-9]+|features|unprivileged|onboot):'
systemctl list-units --all --type=service --no-pager | grep -Ei 'skynet.*(knowledge|mineru|conversion|night)' || true
lslocks -o COMMAND,PID,PATH | grep 'skynet-knowledge-gpu' || true
pvesh get /cluster/resources --type vm --output-format json |
    python3 -c 'import json,sys; assert not any(str(x.get("vmid"))=="272" for x in json.load(sys.stdin)), "CTID ocupado"'
[[ "$(getent ahostsv4 "$FQDN" | awk '{print $1}' | sort -u)" == "$IP" ]]
pvesh get /pools/SKYNET-LAB >/dev/null

echo "===== ARTEFACTOS DE CT250 SOLO LECTURA ====="
A=basalt-v0.8.0-ada.1-linux-x64.tar.gz
OLD=/opt/basalt-ada-080-lab
P=/opt/basalt-ada/data/profiles/qwen4exp-40x256.prof
pct pull 250 "$OLD/$A" "$T/$A"
pct pull 250 "$P" "$T/qwen4exp-40x256.prof"
(
 cd "$T"
 printf '%s  %s\n' \
   dba6dcebca08d82062e8dfe08c35611297c71d5111f37146a23518bb8aefa681 "$A" \
   ac2ea85465dc54f66cd829cc1d9bbfb322978048c5c14a6d506136bb38c5a40b qwen4exp-40x256.prof |
   sha256sum -c -
)
pct exec 250 -- stat -c '%s %a %U:%G %n' /mnt/modelos/basalt/native-jesdga/Qwen4-35B-A3B-NVFP4.basalt
pct exec 250 -- findmnt -T /mnt/modelos/basalt/native-jesdga/Qwen4-35B-A3B-NVFP4.basalt -o SOURCE,TARGET,FSTYPE,OPTIONS
pct exec 250 -- dpkg-query -W -f='${Package} ${Version}\n' 'libcuda1' 'libnvidia*' 'libcublas*' 'cuda-cudart*' 2>/dev/null | awk 'NF>1' || true

echo "===== CREAR CT272 SIN GPU NI MONTAR PESOS ====="
pct create "$CT" local:vztmpl/debian-13-standard_13.6-1_amd64.tar.zst \
    --hostname skynet-inference --ostype debian \
    --unprivileged 1 --features nesting=1 \
    --cores 12 --memory 98304 --swap 0 \
    --rootfs tank-sata01:32 --pool SKYNET-LAB \
    --net0 "name=eth0,bridge=vmbr0,ip=$IP/24,gw=192.168.0.254,type=veth" \
    --nameserver 192.168.0.254 --onboot 0
pct start "$CT"
pct exec "$CT" -- install -d /opt/skynet-inference/releases /etc/skynet/inference /var/lib/skynet/inference/install-manifest
pct push "$CT" "$T/$A" "/opt/skynet-inference/releases/$A"
pct push "$CT" "$T/qwen4exp-40x256.prof" /etc/skynet/inference/qwen4exp-40x256.prof

echo "===== BASE Y RUNTIME ====="
pct exec "$CT" -- bash -s <<'SH'
set -Eeuo pipefail
[[ "$(hostname -s)" == skynet-inference ]]
for i in {1..30}; do
    if ip route show default | grep -q '^default' && getent ahostsv4 deb.debian.org >/dev/null; then break; fi
    sleep 2
done
getent ahostsv4 deb.debian.org >/dev/null
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get -y upgrade
apt-get install -y --no-install-recommends \
    ca-certificates curl wget git jq unzip zip xz-utils zstd rsync patch \
    file procps iproute2 iputils-ping dnsutils less vim python3 python3-venv
systemctl mask --now ssh.service ssh.socket
test -z "$(ss -H -ltn 'sport = :22')"
[[ "$(python3 --version)" == "Python 3.13.5" ]]

cd /opt/skynet-inference/releases
A=basalt-v0.8.0-ada.1-linux-x64.tar.gz
echo "dba6dcebca08d82062e8dfe08c35611297c71d5111f37146a23518bb8aefa681  $A" | sha256sum -c -
echo "ac2ea85465dc54f66cd829cc1d9bbfb322978048c5c14a6d506136bb38c5a40b  /etc/skynet/inference/qwen4exp-40x256.prof" | sha256sum -c -
tar -xzf "$A"

U=$(mktemp -d)
trap 'rm -rf -- "$U"' EXIT
cd "$U"
UV=uv-x86_64-unknown-linux-gnu.tar.gz
URL=https://github.com/astral-sh/uv/releases/download/0.13.15
curl -fLSs --retry 3 "$URL/$UV" -o "$UV"
curl -fLSs --retry 3 "$URL/$UV.sha256" -o "$UV.sha256"
awk -v f="$UV" 'NR==1 {print $1 "  " f}' "$UV.sha256" | sha256sum -c -
tar -xzf "$UV"
install -m 0755 uv-x86_64-unknown-linux-gnu/uv /usr/local/bin/uv
export PATH="/usr/local/bin:$PATH"
[[ "$(uv --version | awk '{print $2}')" == "0.13.15" ]]
cd /opt/skynet-inference/releases/basalt-v0.8.0-ada.1-linux-x64
uv sync --locked --no-dev --python /usr/bin/python3.13
.venv/bin/python -c 'import numpy,jinja2,regex,yaml,tqdm,PIL,pypdf,psutil; print("BASALT_IMPORTS_OK")'
uv pip check --python .venv/bin/python
file bin/basalt
ldd bin/basalt || true
M=/var/lib/skynet/inference/install-manifest
dpkg-query -W -f='${Package}\t${Version}\n' > "$M/debian-packages.tsv"
uv pip freeze --python .venv/bin/python > "$M/python-pins.txt"
sha256sum /opt/skynet-inference/releases/*.tar.gz /etc/skynet/inference/qwen4exp-40x256.prof > "$M/artifacts.sha256"
test -z "$(ss -H -ltn 'sport = :8134')"
echo "INFERENCE_BASE_OK"
SH
pct status 250
pct status 272
)
