---
name: mikrotik-management
description: MikroTik Oviedo via REST API. GET solo lista explicita; escrituras solo DNS con aprobacion.
---

# MikroTik management (Skynet — Oviedo)

Snapshot dic-2026. Versiones, IPs y estados son datos de momento: verificar en vivo antes de concluir (GET /system/resource, /ip/dns/static, /ip/arp). Nada de este fichero es referencia permanente.

## Conexión (ejemplos autocontenidos, sin dependencias)

- Base URL: `https://192.168.0.254:445/rest/` (servicio www-ssl 445, certificado `oviedo-https`; dispositivo y versión cambian → comprobar en vivo).
- TLS OBLIGATORIO: `--cacert /root/.hermes/secrets/skynet-ca.crt`. Prohibido `-k`/`--insecure` bajo ninguna circunstancia.
- Auth: `--netrc-file /root/.hermes/secrets/mikrotik-oviedo.netrc` (usuario dedicado restringido a la IP de CT251). Nunca leer, mostrar, loguear ni versionar el contenido de secretos.

GET de lista:
```
curl -s --max-time 30 -o /root/SKY-NET01/data/<nombre>.json -w '%{http_code}\n' \
  --cacert /root/.hermes/secrets/skynet-ca.crt \
  --netrc-file /root/.hermes/secrets/mikrotik-oviedo.netrc \
  https://192.168.0.254:445/rest/ip/dns/static
```
PUT (add), PATCH (set), DELETE (remove), POST (comando de consola): mismo patrón con `-X`, `-H 'Content-Type: application/json'` y `--data`/`-d`. Capturar SIEMPRE el código HTTP (`-w '%{http_code}'`) y guardar el cuerpo en fichero; no transcribir respuestas manualmente.

## Lista explícita de endpoints GET permitidos

Solo estos menús, solo lectura. Cualquier otro endpoint GET requiere aprobación humana previa:

- `/system/resource` (versión, plataforma — para verificar snapshot)
- `/system/identity`
- `/ip/service`
- `/ip/address`
- `/ip/dhcp-server`, `/ip/dhcp-server/lease`, `/ip/dhcp-server/network`, `/ip/pool`
- `/ip/arp`
- `/interface` (catálogo; NO `/interface/wireguard` — ver sensibles)
- `/interface/bridge/port`
- `/ip/route`
- `/ip/dns/static`, `/ip/dns/cache`

## Menús prohibidos

- `/user`, `/system/script`, `/system/certificate`, `/system/routerboard` (series): posibles credenciales/datos sensibles.
- `/interface/wireguard` en GET íntegro (sin `.proplist`): devuelve `private-key` (ocurrió en dic-2026 y se saneó el fichero local). **Regla obligatoria: en toda consulta a menús autorizados que puedan contener campos sensibles, usar SIEMPRE `.proplist` con selección explícita de las propiedades no sensibles** (p. ej. `.proplist=name,running,disabled` — verificado directamente contra el dispositivo 2026-12-17: HTTP 200 y solo los campos solicitados más `.id`). Nunca recuperar secretos para sanearlos después: la selección se hace antes, en la consulta. Un menú que requiera campos sensibles sin `.proplist` sigue prohibido.
- Firewall/NAT: fuera de alcance operativo.

## Mapeo API REST ↔ consola (verificado en dic-2026; reconfirmar con manual.mikrotik.com/docs/developer-guides/rest-api)

- `GET` = print → 200 · `PUT` = add → 201 + cabecera `Location` (URL del recurso creado; extraer el `.id` de ahí) · `PATCH` = set → 200 · `DELETE` = remove → 204 cuerpo vacío · `POST` = comando de consola.
- Errores: JSON `error`/`message`/`detail`. 401 = credenciales/grupo sin `rest-api`/IP no permitida; 400 `missing or invalid resource identifier` = ID inexistente o sin `write`; 403 HTML = REST desactivada en el webserver; corte de conexión = IP fuera de `available-from`.
- No declarar ningún código HTTP como verificado si no se capturó (en la prueba de dic-2026 el código del DELETE no se capturó por un typo en `-w`; el rollback se validó por estado final, no por 204).

## Pruebas DNS (patrón obligatorio, con aprobación previa)

1. PRE-CHECK: `GET /rest/ip/dns/static` y guardar inventario original completo (`data/` + fecha). Comprobar que el nombre del registro temporal NO existe ya; si existe, abortar y elegir otro nombre.
2. PUT con: nombre inequívoco (p. ej. `skynetNN-prueba.pika.com.es`), `ttl: 60s` (NO 1h), comment "prueba reversible - eliminar". Esperar 201 y extraer `.id` de `Location`.
3. DELETE EXCLUSIVAMENTE por esa ID (`/rest/ip/dns/static/<id>`); nunca por nombre ni borrar nada más. Capturar el código HTTP.
4. POST-CHECK: `GET /rest/ip/dns/static` y comparar el inventario final COMPLETO con el original (todos los campos, no solo el contador): debe coincidir exactamente y el temporal debe estar ausente. Si no coincide, intervenir manualmente (WinBox) y reportar.

Reglas duras: escrituras SOLO en `/ip/dns/static` y SOLO con aprobación humana previa. El permiso `write` de RouterOS NO está limitado técnicamente a DNS; la restricción es operativa. Nunca modificar/borrar registros existentes sin autorización explícita. Firewall, NAT, VPN, DHCP, interfaces, rutas, usuarios: nunca escritura.

## Referencia de red Oviedo (snapshot dic-2026 — verificar en vivo)

- LAN 192.168.0.0/24, gateway 0.254; WAN por VLAN con IP pública; túnel WG a Gijón (192.168.1.0/24, fase posterior); VPN acceso remoto.
- DHCP pool reducido (~0.1–0.65) + reservas estáticas; DNS ofrecido: 0.254 + un secundario no inventariado (0.225 en dic-2026, sin registro en phpIPAM — verificar).
- DNS split-horizon: `*.pika.com.es` internos solo resuelven vía este router (dominio público aparcado en el registrador). Esquema mixto: la MAYORÍA son CNAME → `npm.pika.com.es` → 0.198 (Nginx Proxy Manager, reverse-proxy por Host), pero existen registros A directos (IoT, NAS, sftpgo, remote). NO generalizar "todo pasa por NPM".

## Evidencia y versionado

- Respuestas API originales en `/root/SKY-NET01/data/` + `MANIFEST.md` (con códigos HTTP).
- Informe: repo `research/SKY-NET01-MIKROTIK-OVIEDO-20261217.md`; guía maestra §8.
- Copia repo: `skills/mikrotik-management/SKILL.md` — mantener sincronizada con la skill nativa.