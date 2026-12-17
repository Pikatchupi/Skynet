# SKY-NET01 — Integración MikroTik Oviedo con Skynet (inventari + conciliación)

Fecha: 2026-12-17 (UTC). Estado: inventario de solo lectura completado; prueba de escritura DNS ejecutada y revertida con aprobación (ver §6.1); skill mikrotik-management creada y versionada. Alcance exclusivo Oviedo (Gijón en fase posterior).

## 1. Acceso y método

- API REST RouterOS: `https://192.168.0.254:445/rest/` (servicio `www-ssl` puerto 445, certificado `oviedo-https`).
- TLS validado siempre con `--cacert /root/.hermes/secrets/skynet-ca.crt` (nunca `-k`). Transparencia: el primer borrador del helper local incluía `-k`; se corrigió ANTES de ninguna captura de datos y la evidencia `dns_static.json` se regeneró con TLS estricto — todas las respuestas persistidas son de llamadas con validación TLS activa.
- Autenticación: `--netrc-file /root/.hermes/secrets/mikrotik-oviedo.netrc` (usuario dedicado `herminio`, restringido a la IP de CT251; permisos declarados read,write,api,rest-api; el efectivo se ejercita solo en la prueba de escritura aprobada).
- Solo GET. No se consultaron menús con posibles credenciales (`user`, `script`, `certificate`) ni firewall/NAT (fuera de alcance).
- Script de trabajo: `/root/SKY-NET01/mt.sh` (guarda cuerpo + código HTTP). Evidencia cruda: `/root/SKY-NET01/data/` (15 endpoints, todos HTTP 200; ver `data/MANIFEST.md`). Respuestas API originales conservadas sin transcribir.
- Router: MikroTik **hAP ax^2**, RouterOS **7.25.1**, identidad `hAP` (defecto), plataforma arm64.

### API REST oficial (aprendido de manual.mikrotik.com/docs/developer-guides/rest-api)

- Cada menú es una URL bajo `/rest`; JSON wrapper de la API binaria: mismos menús, parámetros y permisos que la consola.
- Mapeo: `GET`=`print` (200), `PUT`=`add` (201, cabecera `Location`), `PATCH`=`set` (200), `DELETE`=`remove` (204 cuerpo vacío), `POST`=cualquier comando de consola (p. ej. `/rest/ip/dns/static/add` o `/rest/console/inspect`).
- Errores: cuerpo JSON con `error`/`message`/`detail`. 401 = credenciales/grupo sin `rest-api`/IP no permitida; 400 `missing or invalid resource identifier` = PATCH/DELETE mal aplicados (ID inexistente, o usuario sin `write`); 403 HTML = `rest-api` desactivado en el servicio web; corte de conexión = IP fuera de `available-from`.
- Límite: comandos < 60 s; una petición por usuario en cola.

## 2. Inventario del router (hechos)

### 2.1 Direcciones IP

| Interfaz | Dirección | Rol |
|---|---|---|
| bridge | 192.168.0.254/24 | LAN Oviedo (gateway) |
| vlan20 | 195.160.227.185/22 | WAN pública (VLAN ISP) |
| wireguard1 | 10.255.255.2/30 | Túnel a Gijón |
| back-to-home-vpn | 192.168.216.1/24 | VPN acceso remoto |

### 2.2 Interfaces (13)

`bridge` (puertos: ether2-5, WiFi Skyn3t, Skyn5t), ether1 (fuera del bridge, sin IP), WiFi `Trilinet` (fuera del bridge), `vlan20` (WAN), 2 WG (`wireguard1`, `back-to-home-vpn`), `lo`. Nota: la WiFi `Trilinet` no es puerto del bridge — hipótesis: reservada/olvido relacionado con la red de Gijón; sin tráfico observable.

### 2.3 Rutas

- Por defecto: `0.0.0.0/0` vía 195.160.224.1 (vlan20, dinámica).
- `192.168.1.0/24` (Gijón) vía `wireguard1`, comment "Ruta a Gijon", activa. Existe una segunda entrada estática 1.0/24 sin gateway `inactive=true` (redundante).
- Conectadas: 0.0/24 bridge, 10.255.255.0/30, 192.168.216.0/24, 195.160.224.0/22.

### 2.4 DHCP

- Servidor único `defconf` en `bridge`; red 192.168.0.0/24; gateway 0.254; **DNS: 0.254 + 0.225**; lease 30m; sufijo de entradas DNS dinámicas `lan` (`add-dns-entries-suffix`).
- Pool `dhcp`: 192.168.0.1–0.65 (65 total, 8 usadas). El resto de direcciones activas son reservas estáticas (`dynamic=false`): 0.10, 0.51, 0.64, 0.65, 0.111, 0.113, 0.115, 0.129–0.142 (familias bound) y 0.49, 0.50, 0.52, 0.66, 0.97, 0.100, 0.101, 0.145, 0.146, 0.156, 0.242 (estado `waiting`, sin cliente confirmado).
- 29 leases en total; ninguno con hostname activo reportado.

### 2.5 DNS estático (20 registros — verificado, coincide con lo declarado)

- `router.lan` A 0.254 (defconf); `npm.pika.com.es` A 0.198 (comment NGINX).
- CNAME → `npm.pika.com.es`: nube (Immich), gcm (Guacamole), prx (Proxmox), traccar, oviedo, www.hernandez-abogados.com, hernandez-abogados.com (Frany/FranyD), ender, ipadm (phpipadm), ia, ha.
- A directos: remote.pika.com.es → **0.158 y 0.165 (duplicado, ver N1)**, remote 0.158 comment "Rust"; luz 0.129; endert y cr10t → **ambos 0.137 (N2)**; sftpgo 0.198; nas 0.241.
- `/ip/dns/cache` (297 entradas): los nombres pika resuelven como se espera, salvo `tmts1` y `www.pika.com.es`, que vienen del upstream apuntando a `parkingsrv0.dondominio.com` (dominio aparcado en el registrador; N3). El router reenvía a internet por DNS cifrado (conexión observada WAN→45.142.233.210:443).

### 2.6 Servicios habilitados (hecho; la exposición real depende del firewall, no consultado)

`available-from` vacío en todos (sin restricción de origen a nivel de servicio; la restricción de herminio es a nivel de usuario): ftp 21, telnet 23, ssh 22, www 80, reverse-proxy 443 (cert none), www-ssl 445 (cert `oviedo-https`), winbox 8291, api 8728, api-ssl 8729 (cert none), btest 2000, discover 5678, wproxy 8080, resolver 53 (+59200). Observación de seguridad: ftp/telnet/api en claro habilitados — valorar con el responsable (no se modifica nada en esta fase).

### 2.7 ARP (64 entradas)

Detalle completo en `data/arp.json`.MACs Proxmox (bc:24:11:*) confirmando en vivo: 0.164 CT250, 0.165 CT251, 0.166 CT257, 0.168 CT102, 0.170 CT255, 0.171 CT256, 0.173 CT259, 0.174 CT260, 0.190 VM258, 0.198 NPM, 0.245 nodo. Residuales: MAC de VM254 (detenida) en 0.8 y 0.169 (N9); MAC de CT257 también en 0.172 (CT252 detenido) — entrada ARP anómala/residual. Sin entrada ARP: 0.167 (CT253 running; envejecimiento de caché, N10), 0.195/0.199 (prxovi1, fuera de alcance).

## 3. Arquitectura de red y esquema DNS (Nginx Proxy Manager)

- **Router MikroTik Oviedo** (hAP ax^2, 0.254): gateway LAN, DHCP, DNS split-horizon y WAN pública por VLAN 20.
- **DNS split-horizon**: el router es la única fuente de los nombres internos `*.pika.com.es` y `*.hernandez-abogados.com`. El dominio público pika.com.es está aparcado (dondominio), así que cualquier consulta fuera del router (0.254/0.225) devuelve parking, no servicios.
- **Esquema NPM**: casi todos los servicios son CNAME → `npm.pika.com.es` → **192.168.0.198** (Nginx Proxy Manager, VM de prxovi1 según guía). NPM termina TLS y hace reverse-proxy por cabecera Host hacia los backend (0.193–0.202 y otros). Excepciones: A directos a NPM (`sftpgo` 0.198) y A a equipos IoT (`luz` 0.129, `endert`/`cr10t` 0.137, `nas` 0.241, `remote` 0.158/0.165).
- **prxovi1** aloja los servicios (NPM, phpIPAM, traccar, immich, guacamole, wordpress, RustDesk, filebrowser, sftpgo, HA) en el bloque 0.193–0.202; no es inventoriable con el MCP actual (solo prxsky1) — límite ya documentado en SKY-IPAM01.
- **Inter-sede**: túnel WireGuard `wireguard1` (10.255.255.0/30) con ruta estática a Gijón 192.168.1.0/24. Gijón queda fuera de esta fase.
- **VPN acceso remoto**: `back-to-home-vpn` (192.168.216.0/24).
- **Segundo DNS 0.225**: ofrecido por DHCP a todos los clientes; MAC bc:24:11:52:b9:bc (OUI Proxmox), sin registro en phpIPAM ni en prxsky1 — hipótesis: VM de prxovi1 (DNS secundario/filtro). Verificar con el responsable.

## 4. Conciliación con SKY-IPAM01 (reutilización, sin repetir trabajos)

Fuentes reutilizadas: `/root/SKY-IPAM01/data/phpipam_addresses.json`, `proxmox_guests.json` y el informe `research/SKY-IPAM01-CONCILIATION-20261217.md`. Verificación en vivo adicional (MCP, hoy): VM253 vision-lfm running 0.167/24 gw 0.254; VM254 ragflow VM stopped.

Resoluciones de hallazgos V de SKY-IPAM01:

- **V1 resuelto (N7)**: w11ov1 0.111 — el ARP del router muestra la MAC virtio de Proxmox (bc:24:11:32:9a:0b); la MAC de phpIPAM (1b:c2:41:13:29:ab) es incorrecta/antigua. La IP llega por reserva DHCP estática, no por IP estática en el guest.
- **V2 resuelto parcialmente (N8)**: SKYNECITO (VM205) está en Oviedo con lease bound 0.10 (MAC = Proxmox). Los registros phpIPAM Skynecito_L/_w en 1.100/1.101 (Gijón) siguen sin MAC y dudosos; además hay reservas estáticas "waiting" en 0.100/0.101 con MACs distintas (posibles equipos físicos con nombres homónimos).
- **V10 resuelto (N11)**: 0.254 es el router de Oviedo (posee la LAN, DHCP y rutas). phpIPAM lo registra como "MikrotikJG / Router Gijon": erróneo (confirma C5). El router no tiene identidad nominal (`hAP`); proponer renombrar/etiquetar (escritura, requiere aprobación).
- **V4/V9 sin cambio**: 0.161/0.162 sin evidencia en el router (coherente con obsoletos, pendiente prxovi1); VM254 detenida, ARP 0.8/0.169 residual (N9).
- **C1 confirmado y ampliado (N15)**: todo el bloque 0.164–0.174 sigue sin registro en phpIPAM y ahora con evidencia ARP en vivo; además 0.225 (DNS), 0.241 (NAS) y varios IoT (0.3–0.15) tampoco están registrados.

## 5. Hallazgos nuevos (hechos vs hipótesis)

Matriz completa en `/root/SKY-NET01/reconciliation.json` (N1–N15). Resumen:

**Hechos confirmed:**
- N1: `remote.pika.com.es` duplicado: A 0.158 ("Rust") + A 0.165 (CT251 hermes-agent, sin comment). Los clientes reciben ambas.
- N2: `endert` y `cr10t` → ambos 0.137, pero phpIPAM dice 0.137 = Tas-E3D-ng (0.135 = Tas-enderwire, 0.136 = Tas-CR10).
- N3: `tmts1` y `www.pika.com.es` resuelven al parking del registrador (no están en el DNS del router).
- N4: 0.242 prxbckov — MAC de phpIPAM/reserva DHCP (d4:3d:7e:…) ≠ MAC observada en ARP (f0:12:04:…). Posible conflicto de IP o MAC cambiada.
- N12: ftp/telnet/api-ssl habilitados sin restricción de origen a nivel de servicio.

**Hipótesis (requieren verificación humana):**
- N1/N6: 0.158 podría ser un RustDesk obsoleto o mal apuntado (phpIPAM registra RustDesk en 0.197); el segundo registro A hacia 0.165 (CT251) podría ser un alias deliberado de Hermes o un error — preguntar al responsable antes de tocar nada.
- N2: o los comments DNS son correctos y las IPs wrong, o phpIPAM está desactualizado en la familia Tasmota.
- N4: conflicto real 0.242 vs entrada ARP ajena.
- N5: 0.225 como DNS secundario de prxovi1.
- N13/N14: VLAN WiFi Trilinet huérfana; MAC de VM258 en 0.9/0.12.

Regla aplicada: ninguna IP se da por obsoleta solo por no responder ping; se clasifica por evidencia convergente (ARP+lease+registros+fuente).

## 6. Prueba reversible de escritura DNS (PROPUESTA — pendiente de aprobación)

Objetivo: verificar el permiso `write` efectivo del usuario `herminio` sin tocar registros existentes.

1. `PUT /rest/ip/dns/static` con `{"name":"skynet01-prueba.pika.com.es","address":"192.168.0.254","type":"A","ttl":"1h","comment":"SKY-NET01 prueba reversible - eliminar"}` → esperado 201 + `Location`.
2. `GET /rest/ip/dns/static` → esperado 200 con 21 registros (el temporal presente).
3. (Opcional) resolución desde CT251 contra 0.254 para verificar servicio.
4. `DELETE <URL del registro del paso 1>` → esperado 204.
5. `GET /rest/ip/dns/static` → esperado 200 de vuelta a 20 registros (rollback verificado).

Reversibilidad total: el registro es nuevo, con TTL 1h, nombre inequívoco y comment de borrado; no se modifica ningún registro existente. Rollback de emergencia: `DELETE` manual vía WinBox si algo fallara.

### 6.1 Resultado (ejecutada con aprobación 2026-12-17)

| Paso | Llamada | Resultado |
|---|---|---|
| 1 | `PUT /rest/ip/dns/static` (registro temporal) | HTTP 201, `Location: .../ip/dns/static/*16` |
| 2 | `GET /rest/ip/dns/static` | HTTP 200, 21 registros, temporal presente (`.id=*16`, ttl 1h) |
| 3 | `DELETE /rest/ip/dns/static/*16` | ejecutado (cuerpo vacío; **código HTTP no capturado** por typo en `-w` — no se declara 204 verificado) |
| 4 | `GET /rest/ip/dns/static` | HTTP 200, 20 registros, `skynet01-prueba` ausente → rollback verificado por estado final |

Conclusión: permiso `write` del usuario `herminio` efectivo vía REST. Verificación adicional de no-ingerencia (comparación campo a campo de inventarios completos): los 20 registros originales son IDÉNTICOS antes y después de la prueba (nombre, tipo, dato, comment, disabled, ttl y `.id`); `wtest2_get_list.json` = originales + el temporal único. Evidencia: `data/wtest1_put_body.json`, `wtest1_put_headers.txt`, `wtest2_get_list.json`, `wtest3_delete_body.json`, `wtest4_get_final.json`.

## 7. Evidencia

- `/root/SKY-NET01/data/*.json` — respuestas API originales (15 endpoints, HTTP 200), `MANIFEST.md`.
- `/root/SKY-NET01/reconciliation.json` — matriz N1–N15.
- `/root/SKY-NET01/mt.sh` — procedimiento reproducible de consulta (helper opcional; la skill incluye ejemplos curl autocontenidos sin dependencia del helper).
- Saneamiento: `data/wireguard.json` contenía `private-key` (GET íntegro de `/interface/wireguard`); eliminado el campo el 2026-12-17 tras la revisión de la skill. Menú prohibido en GET íntegro a partir de ahora.
- Datos SKY-IPAM01 reutilizados en `/root/SKY-IPAM01/data/`.

## 8. Límites

- Solo Oviedo. Gijón (Trilinet 1.0/24) pendiente de fase posterior.
- No se modificó firewall, NAT, VPN, DHCP, interfaces ni rutas; no se consultaron menús con credenciales.
- Escritura RouterOS no verificada hasta la prueba aprobada. El permiso `write` de RouterOS no está limitado técnicamente a DNS; la restricción a DNS es operativa (esta skill y su aprobación), no técnica.