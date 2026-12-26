# SKYNET WEB01 — Creative Web Studio (CT278 skynet-web)

Servicio de páginas web estáticas creativas bajo `https://web.pika.com.es/`,
con galería en la raíz y catálogo `sites.json` (sin backend, sin BBDD, sin CMS).

## Topología

```
usuario
  → DNS interno (MikroTik): CNAME web.pika.com.es → npm.pika.com.es   [DNS público: lo gestiona el usuario]
  → NPM (prxovi1): Proxy Host id=19, TLS wildcard *.pika.com.es (id=18), ssl_forced, http2
  → CT278 skynet-web (192.168.0.167:80, nginx)
  → /srv/www
       index.html            galería (HTML/CSS/JS puro)
       sites.json            catálogo {version, updated, sites:[…]}
       assets/               galería: gallery.css, gallery.js
       captures/<slug>.png   miniaturas
       <slug>/               una página por directorio
```

- IPAM: 192.168.0.167/24 reservado (phpIPAM id=83, subnet 28, hostname skynet-web.pika.com.es).
- DNS interno: CNAME id=`*2E`, TTL 1d.
- Proxmox: CT278, pool SKYNET, Debian 13 (template 13.6), 1 core, 256 MB, 4 GB rootfs
  (tank-sata03), onboot, protection=1, unprivileged.

## Componentes de este directorio

| Fichero | Función |
|---|---|
| `gallery/` | Galería estática (index.html, assets/, sites.json inicial vacío). |
| `publish-page.sh` | Publicación/retirada de páginas: rsync + catálogo JSON validado + verificación HTTP. Desde CT274. |
| `install-runtime.sh` | Receta idempotente del runtime (nginx, directorios, vhost, galería opcional). |
| `ACCEPTANCE-20261225.md` | Evidencia de aceptación WEB01/WEB02. |
| `../../../skills/creative-web-studio/SKILL.md` | Skill Hermes: flujo creativo completo (diseño → construcción → validación visual → publicación). |

## Instalación del runtime (operador autorizado)

Ejecutar `install-runtime.sh` dentro de CT278 como root, con la identidad Linux ya provisionada conforme a ACCESS-POLICY. Si se aporta `gallery_dir`, debe ser una copia de confianza legible por el publicador. El script instala y configura nginx como operador y copia los recursos de la galería como henry. No concede sudo ni necesita que el agente lo tenga. Validar permisos efectivos y acceso al finalizar. Receta revisada sintácticamente el 26/12; no reinstalada sobre el servicio operativo.

## Publicación (desde CT274, perfil hermes; usuario remoto henry)

```bash
~/skynet-repo/clean-install/containers/web/publish-page.sh publish <slug> <dir-construido> \
  --name "Nombre" --description "Descripción" --capture <png>
~/skynet-repo/clean-install/containers/web/publish-page.sh remove <slug>
~/skynet-repo/clean-install/containers/web/publish-page.sh list
```

Reglas del mecanismo:

- Slug `[a-z0-9-]` (1–40), único; **nunca sobrescribe** un slug existente.
- `remove` mueve el directorio a `~/.web01-trash` en CT278 (recuperable) y actualiza el catálogo.
- El catálogo se valida como JSON antes de escribirlo; escritura atómica (`sites.json.new` + `mv`).
- Verificación final HTTP 200 vía NPM con `--resolve` a 192.168.0.198.
- No requiere sudo en el servidor; opera íntegramente como henry.

## Operación del servidor

- SSH: alias `skynet-web` (usuario henry, host key ED25519 fijada en
  `~/.ssh/known_hosts_henry`). La publicación ordinaria no requiere sudo; las operaciones de sistema corresponden al operador autorizado según ACCESS-POLICY. El 26/12 se verificó la ausencia de sudo general y el acceso SSH, escritura y listado posteriores.
- nginx vhost: `/etc/nginx/sites-available/skynet-web` → root `/srv/www`,
  `autoindex off`, dotfiles denegados, `sites.json` con `Cache-Control: no-store`.
- Permisos: `henry:skynet-operators`, directorios 2775 (setgid), ficheros 0644.
- Verificación interna de la ruta completa:
  ```bash
  curl -s -o /dev/null -w "%{http_code}\n" \
    --resolve web.pika.com.es:443:192.168.0.198 https://web.pika.com.es/
  ```

## Límites operativos

- Solo estático: sin backend, BBDD ni formularios con servidor.
- CT278: 4 GB de disco — comprimir medios; avisar si una página supera ~50 MB.
- Un único contenedor, Proxy Host y registro DNS: no crear infraestructura
  adicional por página.
- La galería y las páginas se sirven por HTTP/1.1 interno detrás de NPM (TLS
  terminada en el proxy).

## Backups

CT278 está en el pool SKYNET. Su primera copia se confirmó en el ciclo nocturno del 26/12 (7/7 CT SKYNET, TASK OK); el coordinador completó todas las fases programadas. Ver [aceptación](ACCEPTANCE-20261225.md). Restauración independiente pendiente en BACKUP & DISASTER RECOVERY.
