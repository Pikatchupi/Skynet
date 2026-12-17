---
name: mikrotik-management
description: Gestionar MikroTik Oviedo via REST API. Inventario lectura; escrituras solo DNS con aprobacion.
---

# MikroTik management (Skynet — Oviedo)

## Conexión

- Base URL: `https://192.168.0.254:445/rest/` — MikroTik hAP ax^2, RouterOS 7.25.1, identidad `hAP`.
- TLS OBLIGATORIO: `--cacert /root/.hermes/secrets/skynet-ca.crt`. Prohibido `-k`/`--insecure`.
- Auth: `--netrc-file /root/.hermes/secrets/mikrotik-oviedo.netrc` (usuario `herminio`, restringido a IP de CT251 192.168.0.165). Nunca leer, mostrar, loguear ni versionar el contenido de secretos.
- Helper: `/root/SKY-NET01/mt.sh <ruta-api> <nombre>` guarda cuerpo + código HTTP en `/root/SKY-NET01/data/`.
- Comprobar SIEMPRE código HTTP y cuerpo. Errores: JSON con `error`/`message`/`detail`.

## Mapeo API REST ↔ consola (verificado 2026-12-17)

- `GET` = print → 200 (lista o recurso único)
- `PUT` = add → 201 + cabecera `Location` con la URL del recurso creado
- `PATCH` = set → 200
- `DELETE` = remove → 204 (cuerpo vacío)
- `POST` = cualquier comando de consola (p. ej. `/rest/ip/dns/static/add`)
- 401 = credenciales inválidas, grupo sin `rest-api`, o IP no permitida; 400 `missing or invalid resource identifier` = ID inexistente en PATCH/DELETE o usuario sin `write`; 403 HTML = REST API desactivada en el webserver (`rest-plain`/`rest-secure`); corte de conexión = IP fuera de `available-from` del servicio.

## Endpoints GET verificados (dic-2026, HTTP 200)

`/system/resource`, `/system/identity`, `/ip/service`, `/ip/address`, `/ip/dhcp-server`, `/ip/dhcp-server/lease`, `/ip/dhcp-server/network`, `/ip/pool`, `/ip/arp`, `/interface`, `/interface/wireguard`, `/interface/bridge/port`, `/ip/route`, `/ip/dns/static`, `/ip/dns/cache`.

## Menús prohibidos (posibles credenciales)

No consultar `/user`, `/system/script`, `/system/certificate`, `/system/routerboard` (series). Tampoco firewall/NAT (fuera de alcance operativo).

## Reglas de aprobación (OBLIGATORIAS)

- GET: libres.
- Escrituras (PUT/PATCH/DELETE/POST): SOLO `/ip/dns/static`, SOLO con aprobación humana previa y patrón reversible: crear registro temporal (nombre inequívoco, TTL 1h, comment "prueba reversible - eliminar") → verificar 201 + GET → DELETE → verificar estado final. Nunca modificar registros existentes sin autorización explícita.
- El permiso `write` de RouterOS NO está limitado técnicamente a DNS; la restricción a DNS es operativa (esta skill + aprobación), no técnica.
- Firewall, NAT, VPN, DHCP, interfaces, rutas, usuarios: nunca escritura.
- Prueba de escritura ejecutada y verificada 2026-12-17: PUT 201 (Location `*16`) → GET 21 → DELETE → GET 20 (rollback confirmado).

## Referencia de red Oviedo (estable)

- LAN 192.168.0.0/24, gateway 0.254 (bridge: ether2-5 + WiFi Skyn3t/Skyn5t); WAN vlan20 195.160.227.185/22, gw 195.160.224.1.
- Gijón: túnel wireguard1 10.255.255.0/30, ruta estática 192.168.1.0/24 (fase posterior, fuera de alcance actual).
- VPN acceso remoto: back-to-home-vpn 192.168.216.0/24.
- DHCP `defconf`: pool 0.1–0.65 + reservas estáticas; DNS 0.254+0.225; lease 30m; sufijo `lan`.
- DNS split-horizon: `*.pika.com.es` internos → CNAME `npm.pika.com.es` → 0.198 (Nginx Proxy Manager, reverse-proxy por Host); dominio público aparcado (dondominio).

## Evidencia y versionado

- Respuestas API originales en `/root/SKY-NET01/data/` + `MANIFEST.md` (no transcribir manualmente).
- Informe: repo `research/SKY-NET01-MIKROTIK-OVIEDO-20261217.md`; guía maestra §8 (procedimiento reproducible de integración).
- Copia repo: `skills/mikrotik-management/SKILL.md` — mantener sincronizada con la skill nativa.