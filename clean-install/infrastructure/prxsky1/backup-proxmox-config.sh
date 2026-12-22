#!/bin/bash
set -euo pipefail
umask 077

HOST="prxsky1"
NAS="192.168.0.241"
DEST="/ZPOOL_OVI_MECH0/backups-skynet/prxsky1"
FECHA=$(date +%Y%m%d-%H%M%S)
ARCHIVO="${HOST}-config-${FECHA}.tar.gz"
TMP=$(mktemp -d)

trap 'rm -rf "$TMP"' EXIT

echo "Generando copia de configuración de $HOST..."

mkdir -p "$TMP/inventario"

pveversion -v > "$TMP/inventario/pveversion.txt"
dpkg-query -W > "$TMP/inventario/paquetes.txt"
lsblk -f > "$TMP/inventario/discos.txt"
zpool status > "$TMP/inventario/zpool-status.txt"
zfs list > "$TMP/inventario/zfs-list.txt"

tar -czf "$TMP/$ARCHIVO" \
    -C / \
    etc/pve \
    etc/network/interfaces \
    etc/hosts \
    etc/hostname \
    etc/apt \
    etc/modprobe.d \
    etc/systemd/system \
    usr/local/sbin \
    -C "$TMP" inventario

echo "Enviando copia a la NAS..."

scp -q -o BatchMode=yes \
    "$TMP/$ARCHIVO" "root@$NAS:$DEST/$ARCHIVO"

echo "Verificando integridad..."

HASH_LOCAL=$(sha256sum "$TMP/$ARCHIVO" | awk '{print $1}')

HASH_REMOTO=$(ssh -o BatchMode=yes "root@$NAS" \
    "sha256sum '$DEST/$ARCHIVO'" | awk '{print $1}')

[[ "$HASH_LOCAL" == "$HASH_REMOTO" ]] || {
    echo "ERROR: Los hashes no coinciden." >&2
    exit 1
}

echo "Copia verificada correctamente."

echo "Aplicando retención de 15 copias..."

ssh -o BatchMode=yes "root@$NAS" \
    "find '$DEST' -maxdepth 1 -type f -name '${HOST}-config-*.tar.gz' -printf '%f\n' | sort -r | tail -n +16 | while IFS= read -r f; do rm -f -- '$DEST/'\"\$f\"; done"

echo "Backup de configuración completado: $ARCHIVO"
