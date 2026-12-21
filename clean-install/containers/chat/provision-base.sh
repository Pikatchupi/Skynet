#!/usr/bin/env bash
# CHAT01-B — reconstrucción desde evidencia del 21/12/2026.
# Ejecutar únicamente en prxsky1 con CT276 inexistente.
set -Eeuo pipefail
[[ ${1:-} == --apply ]] || { echo "Uso: $0 --apply"; exit 2; }
[[ $(hostname -s) == prxsky1 ]]
CT=276
IP=192.168.0.164
FQDN=skynet-chat.pika.com.es
TEMPLATE=local:vztmpl/debian-13-standard_13.6-1_amd64.tar.zst
[[ ! -e /etc/pve/lxc/$CT.conf && ! -e /etc/pve/qemu-server/$CT.conf ]]
[[ $(getent ahostsv4 "$FQDN" | awk '{print $1}' | sort -u) == "$IP" ]]
if ping -c 2 -W 1 "$IP"; then echo "IP ocupada"; exit 1; fi
command -v arping >/dev/null
arping -D -I vmbr0 -c 3 "$IP"
pvesm path "$TEMPLATE" | xargs -r test -f
pct create "$CT" "$TEMPLATE" --hostname skynet-chat --ostype debian \
  --unprivileged 1 --features nesting=1 --cores 4 --memory 8192 --swap 2048 \
  --rootfs tank-sata02:32 --mp1 tank-sata02:32,mp=/opt/open-webui-data,backup=1 \
  --net0 "name=eth0,bridge=vmbr0,gw=192.168.0.254,ip=$IP/24,hwaddr=BC:24:11:09:E5:1F,type=veth" \
  --nameserver 192.168.0.254 --onboot 0
pct start "$CT"
pct config "$CT"
pct exec "$CT" -- ip -br a
pct exec "$CT" -- df -h / /opt/open-webui-data
echo CHAT_BASE_OK
