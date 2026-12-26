#!/usr/bin/env bash
# WEB01 — Runtime de skynet-web (CT278): nginx + directorios + vhost + galería.
# Receta idempotente de administración. Ejecutar DENTRO del CT como root
# por operador autorizado (no por el agente):
#   bash install-runtime.sh /ruta/local/gallery
# La identidad henry/skynet-operators debe estar provisionada según ACCESS-POLICY.
# Los recursos de galería deben ser legibles para henry; no se concede sudo.
# <gallery_dir> es opcional; por defecto <dir-de-este-script>/gallery si existe.
#
# Nota: el rsync de la galería EXCLUYE sites.json para no pisar el catálogo en
# vivo; el catálogo inicial solo se copia si /srv/www/sites.json no existe.
set -euo pipefail
export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
[[ $EUID -eq 0 ]] || { echo 'ERROR: requiere operador root dentro del CT' >&2; exit 1; }
id henry >/dev/null
getent group skynet-operators >/dev/null

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" 2>/dev/null && pwd || true)"
GALLERY_DIR="${1:-${SCRIPT_DIR:-}/gallery}"

echo "== paquetes (nginx, rsync) =="
if ! dpkg -s nginx >/dev/null 2>&1; then
  apt-get update -qq
  apt-get install -y -qq nginx
fi
if ! dpkg -s rsync >/dev/null 2>&1; then
  apt-get update -qq
  apt-get install -y -qq rsync
fi

echo "== estructura /srv/www =="
install -d -o henry -g skynet-operators -m 2775 /srv/www
runuser -u henry -- install -d -m 2775 /srv/www/assets /srv/www/captures

echo "== vhost nginx =="
tee /etc/nginx/sites-available/skynet-web >/dev/null <<'NGINX'
server {
    listen 80 default_server;
    listen [::]:80 default_server;
    server_name web.pika.com.es skynet-web.pika.com.es skynet-web _;
    root /srv/www;
    index index.html;
    autoindex off;
    add_header X-Content-Type-Options nosniff always;
    location ~ /\. { deny all; return 404; }
    location = /sites.json {
        add_header Cache-Control "no-store";
    }
    location / {
        try_files $uri $uri/ =404;
    }
}
NGINX
rm -f /etc/nginx/sites-enabled/default
ln -sf /etc/nginx/sites-available/skynet-web /etc/nginx/sites-enabled/skynet-web
nginx -t
systemctl enable --now nginx
systemctl reload nginx 2>/dev/null || systemctl restart nginx

echo "== galería =="
if [ -d "$GALLERY_DIR" ]; then
  runuser -u henry -- rsync -a --no-owner --no-group --chmod=D2775,F0644 --exclude 'sites.json' "$GALLERY_DIR"/ /srv/www/
  if [ ! -f /srv/www/sites.json ]; then
    runuser -u henry -- rsync -a --no-owner --no-group --chmod=F0644 "$GALLERY_DIR"/sites.json /srv/www/
  fi
  echo "galería desplegada desde: $GALLERY_DIR"
else
  echo "AVISO: sin directorio de galería ($GALLERY_DIR); se omite el despliegue"
fi

echo "== estado =="
systemctl is-active nginx
systemctl is-enabled nginx
ls -la /srv/www/