# ACCEPTANCE WEB01/WEB02 — SKYNET Creative Web Studio (2026-12-25)

Estado: **ACEPTADO funcionalmente**. Actualización 2026-12-26: backup confirmado, skill instalada y comprobación HTTPS positiva desde el host; endurecimiento validado. Ver §8.
Entorno: CT274 (agente/hermes) → CT278 skynet-web (192.168.0.167) → NPM prxovi1 (192.168.0.198).

## 1. Identidad y acceso CT278

- CT creado por el operador (no por el agente): Debian 13, no privilegiado, pool SKYNET,
  onboot=1, protection=1, 1 vCPU, 256 MB, 4 GB rootfs tank-sata03. API
  `/nodes/prxsky1/lxc/278/status/current`: `running`.
- SSH: alias `skynet-web` → henry@192.168.0.167. `ssh-keyscan` ED25519
  `SHA256:Z/rT5MfQW/wCT4brCOrD2Gbn7KMjhU2MBiCxk5cfUvs` coincide con la fingerprint
  facilitada por el operador; fijada en `~/.ssh/known_hosts_henry`,
  `StrictHostKeyChecking yes`.
- Identidad henry y pertenencia a los grupos de servicio verificadas nuevamente el 26/12; los identificadores numéricos reales prevalecen sobre los históricos y no se presuponen entre contenedores.
- Publicación sin privilegios administrativos: escritura efectiva comprobada como henry. El operador retiró sudo general; `visudo -c` PASS, `sudo -l -U henry` deniega sudo, creación y retirada de fichero temporal como henry PASS. Nginx activo y syntax OK; galería y página existente HTTP 200. SSH desde el agente con identidad henry, prueba de escritura y `publish-page.sh list` PASS. No se repitió ciclo publish/remove tras endurecimiento; ya estaba validado con ejecución sin sudo el 25/12. Sin cambios de ACL de Proxmox, SKYLAB ni red por esta actualización.

## 2. Runtime del servicio

- nginx 1.24 (Debian 13): `systemctl is-active` = active, `is-enabled` = enabled;
  `nginx -t` OK. rsync 3.5.0 instalado.
- Vhost `/etc/nginx/sites-available/skynet-web` → root `/srv/www`:
  `autoindex off`, `location ~ /\.` denegado (404), `sites.json` con
  `Cache-Control: no-store`, `X-Content-Type-Options: nosniff`, default eliminado.
- Árbol `/srv/www`: `henry:skynet-operators`, directorios 2775 (setgid), ficheros 0644.
- Recursos: ~38 MB RAM usados de 256 MB; ~1 GB de 4 GB rootfs.
- Swap 128 MB configurado en PVE pero **inactivo dentro del CT** (el template no lo
  activa): no bloqueante, documentado.

## 3. Galería y ruta completa

- Ficheros: `index.html` (3693 B), `sites.json` v1 (inicial vacío),
  `assets/gallery.css` (147 líneas), `assets/gallery.js` (113 líneas). Sin
  dependencias externas ni backend.
- HTTP vía NPM (`curl --resolve web.pika.com.es:443:192.168.0.198`):
  `/` 200 · `/index.html` 200 · `/sites.json` 200 · `/assets/gallery.css` 200 ·
  `/assets/gallery.js` 200. TLS: `*.pika.com.es` (cert id=18, vence 2027-03-01),
  HTTP/2, `ssl_forced`. LAN directa `http://192.168.0.167/`: 200.
  (Un 404 transitorio de `sites.json` durante el reload de nginx no se reprodujo:
  verificación ruta a ruta posterior todo 200.)
- Render visual (chromium headless CLI; `browser_exec`/`donsetch_screenshot` bloquean
  direcciones privadas por diseño — no se saltó ningún control):
  - Escritorio 1440x900 y móvil 390x844 (copia local y servicio real): fondo aurora,
    título con gradiente, capybara de línea, estado vacío con mensaje y pista;
    móvil en una columna, sin desbordes ni texto cortado (vision_analyze).
  - Con entrada publicada: tarjeta con nombre, descripción, fecha, CTA «Visitar →»
    y `<img>` de captura en el DOM.

## 4. Mecanismo de publicación (`publish-page.sh`)

Ciclo completo con slug temporal `prueba-estudio` (retirado al final):

| Prueba | Resultado |
|---|---|
| `publish` (rsync + ownership + captura) | `PUBLICADO … (HTTP 200)`; entrada de catálogo completa {slug,name,description,url,created,updated,capture} |
| DOM galería renderizada | `<img loading="lazy" alt="Captura de Tomatería de Prueba" src="captures/prueba-estudio.png">` |
| Captura directa | `/captures/prueba-estudio.png` 200 |
| Sobrescritura del mismo slug | `ERROR … YA EXISTE`, exit=2, estado intacto |
| `remove` | directorio+captura a `~/.web01-trash` (recuperable); catálogo vacío; `/prueba-estudio/` 404 |
| Validación catálogo | JSON validado antes de escribir; escritura atómica `sites.json.new` → `mv` |

Defecto encontrado y corregido durante la aceptación: el programa python de fusión de
catálogo leía stdin con heredoc (JSONDecodeError sobre catálogo vacío). Corregido con
programa en variable + `python3 -c`; la validación del catálogo impidió escribir
estado inválido en ningún momento.

## 5. Skill

- Skill Hermes `creative-web-studio`: **aprobada e instalada**. El operador confirmó `/skills Approved 1 skills write(s)` y la presencia de SKILL.md; el 26/12 se leyó la skill activa y se verificó que el frontmatter contiene la descripción entre comillas.
- Copia de referencia en el repo: `skills/creative-web-studio/SKILL.md`.

## 6. Documentación

- `clean-install/containers/web/`: `README.md`, `install-runtime.sh` (receta
  idempotente; el rsync de galería excluye `sites.json` para no pisar el catálogo en
  vivo), `publish-page.sh`, este documento.
- `CURRENT_STATE.md`: entrada «2026-12-25 — WEB01/WEB02 … COMPLETADO».

## 7. Backups — PASS 2026-12-26

- CT278 en pool SKYNET (API) ✓.
- Mecanismo en prxsky1: `/etc/cron.d/vzdump` (root-only, no legible como henry),
  `/usr/local/sbin/pbs-backup-hook.sh` (datastore `PBS-BCK2TB`; en `job-init` enciende
  PBS vía Tasmota `pbs-power-on.sh`; copia en `clean-install/infrastructure/prxsky1/`),
  `backup-proxmox-config.timer` diario 03:00 (próximo: 2026-12-26 03:00).
- PBS 192.168.0.242 no responde a ping desde CT274 ni desde prxsky1 (100% pérdida):
  esperable — PBS se enciende solo en ventana de backup (control Tasmota).
  `/var/lib/vz/dump` local vacío (sin respaldo SATA residente).
- Antecedente: CURRENT_STATE 2026-12-23 «PBS1: copias de los seis SKYNET ya
  operativas».
- Evidencia del operador, 26/12: tarea nocturna de los siete CT SKYNET finalizada `TASK OK`; CT278 incluido y primera copia completada en 9 s. El coordinador confirmó estado global OK, backups SKYNET e infraestructura, prune, garbage collection y apagado. SKYDEV no estaba programado en ese ciclo. Duración total del coordinador: 17 min 29 s.
- No implica verificación independiente de integridad ni prueba de restauración. Estas permanecen en BACKUP & DISASTER RECOVERY.

## 8. Pendientes / externos

1. HTTPS de la galería desde el host: HTTP 200 el 26/12. No confundir con validación WAN desde un cliente externo; confirmar DNS público si procede.
2. Swap del CT inactivo dentro del guest (§2) — opcional.
3. Próxima revisión de la skill: eficiencia y cambio de nombre a `skynet-web-studio`; no renombrar ni repetir la aceptación funcional ahora.

## Conclusión

WEB01 y WEB02 cumplen: CT278 operativo con identidad verificada, galería raíz +
catálogo, páginas bajo `/<slug>/`, ruta HTTPS completa vía NPM, mecanismo de
publicación con validaciones y reversibilidad, validación visual, skill y
documentación en Git. Entrega funcional y mínimo privilegio confirmados; pendientes externos explícitos. Receta de instalación revisada para operador root; comprobación sintáctica, sin reinstalación nueva.