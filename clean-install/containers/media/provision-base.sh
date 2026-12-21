#!/usr/bin/env bash
# MEDIA01-C: reconstrucción desde config efectiva.
set -Eeuo pipefail
[[ ${1:-} == --apply ]] || { echo "Uso: $0 --apply"; exit 2; }
[[ $(hostname -s) == prxsky1 ]]
CT=275
IP=192.168.0.165
[[ ! -e /etc/pve/lxc/$CT.conf && ! -e /etc/pve/qemu-server/$CT.conf ]]
[[ $(getent ahostsv4 skynet-media.pika.com.es | awk '{print $1}' | sort -u) == "$IP" ]]
if ping -c 2 -W 1 "$IP"; then echo "IP ocupada"; exit 1; fi
arping -D -I vmbr0 -c 3 "$IP"
pct create "$CT" local:vztmpl/debian-13-standard_13.6-1_amd64.tar.zst \
  --hostname skynet-media --ostype debian --unprivileged 1 --cores 8 --memory 16384 --swap 2048 \
  --rootfs tank-sata02:32 --mp0 tank-sata02:64,mp=/opt/comfyui-models \
  --net0 "name=eth0,bridge=vmbr0,gw=192.168.0.254,ip=$IP/24,hwaddr=BC:24:11:27:8D:AD,type=veth" \
  --nameserver 192.168.0.254 --searchdomain pika.com.es --onboot 0
pct start "$CT"
pct config "$CT"
pct exec "$CT" -- df -h / /opt/comfyui-models
echo MEDIA_BASE_OK
