#!/usr/bin/env bash
# WEB01 — Runtime de skynet-web (CT278): nginx + directorios + vhost + galería.
# Receta idempotente. Ejecutar DENTRO del CT como henry:
#   ssh skynet-web 'bash -s' -- <gallery_dir> < install-runtime.sh
# <gallery_dir> es opcional; por defecto <dir-de-este-script>/gallery si existe.
#
# Nota: el rsync de la galería EXCLUYE sites.json para no pisar el catálogo en
# vivo; el catálogo inicial solo se copia si /srv/www/sites.json no existe.
set -euo pipefail
export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")" 2>/dev/null && pwd || true)"
GALLERY_DIR="${1:-${SCRIPT_DIR:-}/gallery}"

echo "== paquetes (nginx, rsync) =="
if ! dpkg -s nginx >/dev/null 2>&1; then
  sudo -n apt-get update -qq
  sudo -n apt-get install -y -qq nginx
fi
if ! dpkg -s rsync >/dev/null 2>&1; then
  sudo -n apt-get update -qq
  sudo -n apt-get install -y -qq rsync
fi

echo "== estructura /srv/www =="
sudo -n mkdir -p /srv/www/assets /srv/www/captures
sudo -n chown -R henry:skynet-operators /srv/www
chmod 2775 /srv/www /srv/www/assets /srv/www/captures

echo "== vhost nginx =="
sudo -n tee /etc/nginx/sites-available/skynet-web >/dev/null <<'NGINX'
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
sudo -n rm -f /etc/nginx/sites-enabled/default
sudo -n ln -sf /etc/nginx/sites-available/skynet-web /etc/nginx/sites-enabled/skynet-web
sudo -n nginx -t
sudo -n systemctl enable --now nginx
sudo -n systemctl reload nginx 2>/dev/null || sudo -n systemctl restart nginx

echo "== galería =="
if [ -d "$GALLERY_DIR" ]; then
  rsync -a --exclude 'sites.json' "$GALLERY_DIR"/ /srv/www/
  if [ ! -f /srv/www/sites.json ]; then
    rsync -a "$GALLERY_DIR"/sites.json /srv/www/
  fi
  chown -R henry:skynet-operators /srv/www
  find /srv/www -type d -exec chmod 2775 {} +
  find /srv/www -type f -exec chmod 0644 {} +
  echo "galería desplegada desde: $GALLERY_DIR"
else
  echo "AVISO: sin directorio de galería ($GALLERY_DIR); se omite el despliegue"
fi

echo "== estado =="
systemctl is-active nginx
systemctl is-enabled nginx
ls -la /srv/www/