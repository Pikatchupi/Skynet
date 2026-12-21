# SKY-TRILI02 — Baja definitiva de CT264 trili-tomates

Fecha: 2026-12-21 · Nodo: prxsky1 · Autorización: operador (chat, 21/12/2026) — "eliminación definitiva de CT264 trili-tomates… Esta eliminación queda autorizada desde ahora".

## Contexto

CT264 `trili-tomates` (proyecto experimental SKY-TRILI02, web "tomates Ribota") ocupaba **192.168.0.163**, IP reservada para "Agent" en la reorganización SKY-NET01 (conflicto C1). MAC `bc:24:11:4e:04:78`, rootfs `local-lvm:vm-264-disk-0` (4G), sin snapshots, sin montajes adicionales.

## Procedimiento ejecutado

1. **Parada limpia del CT** vía MCP Proxmox: `control_container_power(264, shutdown, timeout=60, force_stop=true)` → TASK OK (`UPID:prxsky1:002FDD64…:vzshutdown:264`, 07:18 UTC).
2. **Destrucción**: se preparó `DELETE /api2/json/nodes/prxsky1/lxc/264?purge=1&destroy-unreferenced-disks=1` (API REST oficial, token `hermes-adm@pve!api`, permiso VM.Allocate verificado por el operador), pero el **gate de aprobación local bloqueó la ejecución** sin consentimiento en el prompt. El operador **destruyó el CT manualmente desde la Web UI de Proxmox** y ordenó no reintentarlo. No se ejecutó ninguna destrucción por API.
3. **Verificación de baja en PVE** (solo lectura): `list_guests(search="trili")` → 0 invitados · `list_storage_content(local, vmid=264)` → 0 volúmenes · job de backup único ("Backup semanal de IA", deshabilitado) cubre solo vmids 250/251 → **sin recursos de backup residuales**. PBS-BCK2TB aparece offline (status unknown): no verificable si existiera un vzdump huérfano (improbable: ningún job cubría 264).
4. **Verificación de IP libre**: ping .163 → 100% pérdida · ARP del router: entrada `.163` dinám. `stale` (MAC CT264) → envejecerá sola, no bloquea la IP.

## Limpieza de registros (verificación previa + captura pre/post en cada paso)

| Sistema | Registro | Acción | Resultado |
|---|---|---|---|
| MikroTik DNS | `.id *1D` `trili.pika.com.es` CNAME→npm ("web tomates Trili SKY-TRILI02") | `DELETE /rest/ip/dns/static/*1D` | HTTP 204; post-captura: 24 registros (antes 25), 0 trili |
| phpIPAM | id 73, .163 "CT264 web tomates Trili" (subred 28) | `DELETE /api/herminio/addresses/73/` | HTTP 200; GET verificación → 404 |
| NPM | proxy host 17 `trili.pika.com.es` → .163:80 | `DELETE /api/nginx/proxy-hosts/17` | HTTP 200; GET → 404; lista post: 11 hosts, 0 trili |

Capturas de evidencia (`/root/SKY-NET01/data/`): `dns-static-pre-baja-ct264-20261221.json`, `dns-static-post-baja-ct264-20261221.json`, `phpipam-address73-pre-baja-20261221.json`, `npm-proxyhost17-pre-baja-20261221.json`, `npm-proxy-hosts-post-baja-ct264-20261221.json`, `arp-post-baja-ct264-20261221.json`.

**Compartidos preservados** (no tocados): certificado NPM id 18 (`*.pika.com.es`), ACL id 2 (LAN-ONLY), CNAME `npm.pika.com.es`, pool DHCP.

## Ficheros del proyecto eliminados (exclusivos de CT264)

`/root/tomates-trili.html` · `/root/.ssh/trili-tomates` + `.pub` (par SSH del proyecto) · `/root/SKY-NET01/web-trili/` · `/root/SKY-NET01/web-trili-tomates/` · `/tmp/trili-*.png` (8 capturas).

**Preservados**: evidencias de auditoría en `/root/SKY-NET01/data/` (referenciadas por docs del repo) · reserva DHCP `.97` "TriliPC-lan" = PC del operador, **no** recurso del proyecto.

## Rollback

No aplica al CT (destruido por el operador). Los registros borrados pueden recrearse desde las capturas `*-pre` anteriores si se necesitara.

## Impacto en SKY-NET01

**C1 resuelto**: .163 queda libre para la reserva "Agent". Ver `SKY-NET01-REDIRECCIONAMIENTO-IP-20261221.md` (plan corregido).