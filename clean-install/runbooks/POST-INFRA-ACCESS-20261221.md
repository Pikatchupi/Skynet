# POST-CLEAN — infraestructura y accesos SKYNET (21–22/12/2026)

Cierre de la sesión de consolidación «Andúril». Los seis CT están construidos y en servicio; no es una certificación de CI-05, ni autorización de retirada del legado. Evidencia: salidas de consola aportadas por el operador en esta sesión; no se han reejecutado los comandos desde Git. El objetivo es preservar identidades y conocimiento técnico a través de reinstalaciones, no copiar estado de SKYDEV.

## Inventario efectivo en prxsky1

LAN real /24, vmbr0, gateway y DNS 192.168.0.254, dominio pika.com.es. El bloque IA 192.168.0.160/27 de IPAM es administrativo, no una VLAN. Todos los CT de la tabla son unprivileged, activos en el inventario final, protección=1. MAC verificadas en pct config.

| Pool | CT | Host | IP (192.168.0.x) | MAC | cores / MiB RAM | onboot / orden |
|---|---:|---|---:|---|---|---|
| SKYNET |272|skynet-inference|161|BC:24:11:FB:F4:C9|12 / 98304|1 / 10|
| SKYNET |270|skynet-knowledge|162|BC:24:11:D3:38:1F|8 / 32768|1 / 20|
| SKYNET |274|skynet-agent|163|BC:24:11:AF:D9:65|4 / 8192|1 / 30|
| SKYNET |276|skynet-chat|164|BC:24:11:09:E5:1F|4 / 8192|1 / 40|
| SKYNET |275|skynet-media|165|BC:24:11:27:8D:AD|8 / 16384|1 / 10|
| SKYNET |271|skynet-office|166|BC:24:11:D2:CD:55|4 / 8192|1 / 10|
| SKYDEV |250|skydev-inference|171|BC:24:11:78:02:6F|12 / 98304|0 / 10|
| SKYDEV |273|skydev-knowledge|172|BC:24:11:05:E6:B8|8 / 32768|0 / 20|
| SKYDEV |251|skydev-agent|173|BC:24:11:8A:DB:E3|4 / 8192|0 / 30|
| SKYDEV |257|skydev-chat|174|BC:24:11:33:94:3B|4 / 8192|0 / 40|
| SKYDEV |261|skydev-media|175|BC:24:11:73:B8:7D|8 / 32768|0 / 10|
| SKYDEV |260|skydev-office|176|BC:24:11:5B:E3:5D|4 / 8192|0 / 10|
| SKYDEV |253|skydev-vision|177|BC:24:11:B1:10:96|12 / 32768|0 / 10|
| SKYDEV |259|skydev-hound|178|BC:24:11:E5:33:71|8 / 16384|0 / 20|

SKYLAB contiene VM103 w11ov1. VM205 SKYNECITO personal, fuera de pools, no eliminada. Pools históricos INFRA-PROD y SKYNET-LAB retirados sin borrar máquinas. No cambiar IDs ni eliminar VMs por deducir obsolescencia.

### POST-POOL01 / POST-BOOT01: PASS de configuración
Bloques originales comprobados y aplicados por el operador (reproducir solo tras comprobar miembros y autorización; no repetir ahora):
```bash
pveum pool add SKYNET --comment "Produccion - Servicios Skynet"
pveum pool add SKYDEV --comment "Desarrollo - Entorno persistente"
pveum pool add SKYLAB --comment "Laboratorio - Maquinas experimentales"
pvesh set /pools/SKYNET --vms 270,271,272,274,275,276 --allow-move 1
pvesh set /pools/SKYDEV --vms 250,251,253,257,259,260,261,273 --allow-move 1
for CT in 270 271 272 274 275 276 250 251 253 257 259 260 261 273; do
    pct set "$CT" --protection 1
done
for CT in 272 271 275; do pct set "$CT" --onboot 1 --startup order=10,up=15,down=120; done
pct set 270 --onboot 1 --startup order=20,up=15,down=120
pct set 274 --onboot 1 --startup order=30,up=15,down=120
pct set 276 --onboot 1 --startup order=40,up=15,down=120
for CT in 250 260 253 261; do pct set "$CT" --onboot 0 --startup order=10,up=15,down=120; done
for CT in 273 259; do pct set "$CT" --onboot 0 --startup order=20,up=15,down=120; done
pct set 251 --onboot 0 --startup order=30,up=15,down=120
pct set 257 --onboot 0 --startup order=40,up=15,down=120
```
El endpoint /pools/{poolid} es deprecated pero disponible y comprobado en el host. Leer configuración primero; creación solo si no existe. No borrar pools hasta confirmar miembros y ACL; no incluir comandos de borrado en un instalador genérico. VM103 fue trasladada a SKYLAB y VM205 liberada de INFRA-PROD a petición del operador.

SKYNET arranca automáticamente; SKYDEV queda a demanda, usar acciones masivas nativas de Proxmox desde su pool, no crear un orquestador nuevo. Orden 10 inference/Office/Media, 20 Knowledge, 30 Agent, 40 Chat; delay 15 y shutdown 120. Es orden de configuración, no prueba de readiness ni arranque paralelo. No se reinició el host. Falta prueba controlada cold boot, NAS/mounts, GPU exclusiva y recuperación de dependencias. Comprobar onboot de VM103 por separado; no asumir apagado.

## Autoridad, almacenamiento y futuro SKYLAB
- SKYNET: auditoría y diagnóstico, producción protegida. Cambios por el humano con autorización específica.
- SKYDEV: administrar máquinas existentes con HermesDev (PVEVMAdmin menos VM.Allocate); protección=1. Creación/eliminación y cambios de alcance fuera de esa autorización requieren operador. Conserva su propia identidad y configuración; no migrar a secretos de SKYNET.
- SKYLAB: PVEVMAdmin permite asignar/crear/eliminar invitados del pool; no PoolAdmin ni admin de datastore. La autonomía de aprovisionamiento queda pendiente de aceptar las reglas de ciclo de vida IP/DNS/recursos; no borrar w11ov1 por ser LAB.
- Usar SATA01/02/03 para trabajos autorizados, preferencia SATA para LAB; NVMe (tank-fikwot-vms/rag) y local-lvm previa autorización humana. **Es política operativa, no restricción ACL técnica**: PVEDatastoreUser concedido a los storages enumerados permite asignar volúmenes según permisos efectivos. No conceder administración de storage. PBS, acceso/uso conforme a autorización. Reservar GPU a SKYNET, ninguna reasignación autónoma.
- Propuesta de orden futuro (sin renumerar hoy): 100–199 general, 200–249 SKYNET, 250–299 SKYDEV, 300–349 SKYLAB LXC, 350–399 LAB VM. Los IDs efectivos son la tabla. Cambios futuros por método nativo con copia/rollback y autorización. Posible límite LAB 32 GiB RAM / 8 vCPU / 200 GiB / 6 invitados (propuesta, no aplicado). Cuotas, rangos y red no están técnicamente impuestos. Futuro segmento LAB tras mover Tasmota a una red real separada y diseñar Jarvis; no tomar direcciones de domótica. IPAM no prueba por sí solo que una IP esté libre.

## POST-ACL01 / ACCESS — identidades persistentes nuevas
No usar root ni reutilizar token de desarrollo. Cuenta de servicio skynet@pve y token api independientes en prxsky1 y prxovi1, expire=0 (sin caducidad), privsep=0 (hereda permisos de la cuenta). El usuario anterior hermes-adm@pve se conserva para SKYDEV. El token no es admin global y no puede cambiar sus ACL por sí mismo.

prxsky1: PVEAuditor en /, HermesSyslog (Sys.Audit Sys.Syslog) en /nodes/prxsky1, HermesSDNUse en /sdn/zones/localnetwork/vmbr0; HermesDev en /pool/SKYDEV; PVEVMAdmin en /pool/SKYLAB; PVEDatastoreUser en /storage/{PBS-BCK2TB,local-lvm,tank-sata01,tank-sata02,tank-sata03,tank-fikwot-vms,tank-fikwot-rag}. Retirados PVEPoolAdmin, DatastoreAdmin de SATA01/02 y ACL temporal HermesBackupTest CT257 del antiguo esquema. HermesDev derivado de PVEVMAdmin existente en versión instalada, retirando VM.Allocate:
```bash
PRIVS=$(pveum role list --output-format json | python3 -c '
import json,sys
r=next(r for r in json.load(sys.stdin) if r["roleid"]=="PVEVMAdmin")
p=r["privs"].replace(","," ").split()
assert "VM.Allocate" in p
print(" ".join(i for i in p if i!="VM.Allocate"))
')
# Crear solo si no existe y comparar privilegios si existe:
pveum role add HermesDev --privs "$PRIVS"
```
Verificar permisos del token en /vms/272 y /vms/205 (auditor), /vms/250 (sin Allocate), /vms/103 y /pool/SKYLAB (Allocate). VM.Config.Disk, Console, GuestAgent.Unrestricted, Snapshot, etc. conceden operación potente en DEV/LAB; protección frente a borrado no equivale a protección de datos internos. No atribuir limitación a SATA al ACL.

prxovi1: PVE 9.1.6, independiente, únicamente PVEAuditor en / y HermesSyslog en /nodes/prxovi1; CT107 VM.Audit, sin permisos de escritura. Sin pools añadidos. No conceder SSH root al agente. El operador hizo transferencia scp entre hosts usando su propia sesión root. Guardar backup privado de user.cfg antes de tocar ACL; no copiar user.cfg ni token.cfg de un host a otro.

Validaciones nativas desde CT274 como hermes: API HTTPS FQDN y CA propia de cada host, sin -k, GET nodes online, /cluster/resources?type=vm 17 visibles prxsky1 (incl. 14 CT, VMs 100/103/205) y 12 prxovi1. FQDN prxsky1.pika.com.es (.245) inicialmente resolvía parking público; añadido A interno, nueva resolución/API PASS. prxovi1.pika.com.es (.241) efectivo PASS; antes hubo respuesta adicional CNAME parking, revisar A/AAAA en NETWORK01. No confundir clusters independientes ni habilitar permisos por tener inventario visible.

### Mapa de accesos de Herminio, CT274
Usuario hermes UID1000, home /home/hermes, ~/.hermes/secrets privado. Usar ficheros nativos sin imprimir valores; TLS verificado. Secretos 0600; CA públicas 0644. Las skills instaladas se encuentran en ~/.hermes/skills/infrastructure/{proxmox-management,phpipam-management,mikrotik-management,npm-management}/SKILL.md y software-development/skynet-repository/SKILL.md. Se conservan en el respaldo cifrado; exportación exacta saneada y sincronización de Git de las skills pendientes de comprobar. No sustituir las antiguas de DEV con credenciales de producción.

| Servicio | Identidad, endpoint | Ficheros privados (nombres, no contenido) | Evidencia |
|---|---|---|---|
| Proxmox prxsky1 | skynet@pve!api, https://prxsky1.pika.com.es:8006/api2/json | prxsky1.header, prxsky1-ca.pem | nodes online, inventario 17, ACL |
| Proxmox prxovi1 | skynet@pve!api independiente, https://prxovi1.pika.com.es:8006/api2/json | prxovi1.header, prxovi1-ca.pem | nodes online, inventario 12, solo auditor |
| NPM 2.17.1 CT107 prxovi1 | usuario de servicio no admin skynet@pika.com.es, https://npm.pika.com.es/api/ | npm.header (Bearer), npm-credentials (identity/secret JSON) | GET proxy-hosts 11, certificates 9, access-lists 2 |
| phpIPAM 1.8.1 CT110 prxovi1 | app skynet, SSL static app code, RW no admin, https://ipadm.pika.com.es/api/skynet/ | phpipam.header | HTTP/JSON éxito, sections 2, subnets 16, devices 2, addresses 62 |
| MikroTik Oviedo | skynet, grupo skynet-rw, https://192.168.0.254:445/rest/ | mikrotik-oviedo.netrc, skynet-ca.crt | system/identity/resource PASS, DNS 36, ARP 73, leases 27 |
| GitHub | repo privado Pikatchupi/Skynet, deploy key dedicada | ~/.ssh/skynet-github_ed25519, .pub, config.d/skynet-github.conf, known_hosts_github | ls-remote/clone PASS y rama limpia en 9131878; push del agente no probado |

NPM: login POST /tokens con identity/secret, renovar mediante GET /tokens?expiry=100y autenticado. No es token literalmente infinito: caduca 2126-12-22T22:19:33+00:00. Visibilidad All, proxy Manage, cert/access-list View (lecturas probadas; asignación/escrituras pendientes de autorización y prueba). No repetir generación si funciona; renovación/rotación con mecanismo nativo. Token histórico de DEV caducó; no resolverlo copiando credenciales nuevas. phpIPAM app code no depende de token dinámico de usuario (6h); mantener app antigua herminio hasta revisar consumidores. Writes con nuevo app no probadas; la anterior sí creó/borró registro temporal en pruebas históricas. Antes de reservar, cotejar IPAM, ambos Proxmox (también invitados apagados), DNS, DHCP, ARP; ping sin respuesta no prueba libertad.

MikroTik hAP ax2 RouterOS 7.25.1: www-ssl 445, certificado oviedo-https SAN IP .254 y Skynet-CA de confianza (validez hasta 2036-12-14); usuario restringido a 192.168.0.163/32, grupo read,write,api,rest-api, resto deshabilitado. RouterOS write no se limita técnicamente a DNS: regla operativa escrituras DNS exclusivamente con aprobación; nada firewall/NAT/VPN/usuarios/etc. Usar .proplist en menús con campos sensibles antes de recuperar datos, no consultar claves. Antiguo herminio estaba limitado a .165/32, explica posible 401 desde DEV .173; no modificarlo aquí. Gijón pendiente separado.

Git: alias github-skynet, StrictHostKeyChecking yes, IdentitiesOnly yes, BatchMode yes, UserKnownHostsFile propio; checkout ~/skynet-repo, git@github-skynet:Pikatchupi/Skynet.git, main, autor local SKYNET/skynet@pika.com.es. La clave es de SKYNET, no de la instalación Hermes. Antes de cambios git status y fetch, pull --ff-only solo si limpio; leer AGENTS.md y registro; no resetear divergencia, no forzar push, no borrar ramas, no versionar secretos. El operador registró deploy key independiente; acceso de lectura validado; no inferir escritura efectiva sin prueba.

Ejemplo de comprobación de API sin exponer token, ejecutado como hermes:
```bash
set -Eeuo pipefail
S="$HOME/.hermes/secrets"
for NODE in prxsky1 prxovi1; do
  API="https://$NODE.pika.com.es:8006/api2/json"
  curl -fsS --max-time 30 --cacert "$S/$NODE-ca.pem" -H @"$S/$NODE.header" "$API/nodes" |
    python3 -c 'import json,sys; print([(x["node"],x["status"]) for x in json.load(sys.stdin)["data"]])'
done
```
No usar -k, no depurar con set -x ni volcar headers. Evitar regenerar identidades funcionales al reinstalar, restaurar desde custodia cifrada, comprobar permisos positivos y negativos sin provocar cambios.

## Conciencia de servicios
SOUL intacto (SHA256 dfec9e4da5c7aaed3dcfc9e671109065dc90e8b7792f6309e2e331ee1a37ffb5); disciplina: usar primero servicio/skill nativos, no inventar resultados, repetir auth solo con causa, no cambios de producción sin autorización ni sustitución por inferencia externa. MEMORY.md anterior erróneamente decía Media/Chat futuros; sustituido por inventario de seis servicios y mapa de acceso, 71 líneas / 3079 bytes; copia anterior MEMORY.md.bak-20261221-225351. Escritura confirmada, carga efectiva en sesión nueva y límite de memoria pendientes de verificar (no asumir que cabe). No añadir todo el inventario a SOUL ni sobrecargar contexto; consultar skills y repo cuando proceda.

Servicios existentes: DonSeTch stdio plugin + Chromium CDP 9222; Hermes browser_exec CDP 9333, perfiles privados separados; HTTP DonSeTch 8765 para Chat; QMD 8181/mcp index pendiente; Office MCP 8001/mcp y alias SFTP skynet-office; Vision LFM auxiliar 8080/v1 CT275. Gateway Hermes native systemd activo. Todas las credenciales separadas de SKYDEV.

## Pendientes de infraestructura (no repetir lo cerrado)
1. NETWORK01: conciliar DNS/IPAM/hosts de 14 CT y hosts físicos, mantener bloque PVE/localhost, distinguir DNS directo vs resolución efectiva getent, NPM/split DNS. Registrar MAC y estado definitivo en IPAM (Agent/Media/Chat ya tienen CT; corregir etiquetas Reserva si procede). Validación prxsky1/prxovi1 hecha para API; no implica toda red saneada. Gijón y futura LAN LAB aparte.
2. Cierre acceso: comprobar nuevas skills desde sesión real Hermes, límite MEMORY, permisos efectivos de tokens con mínimo privilegio y operaciones autorizadas de DNS/IPAM/NPM solo cuando haga falta. No destruir credenciales históricas hasta identificar consumidores. Tras confirmar recuperación eliminar copias temporales de transferencia que no formen parte de custodia (revisar /root/skynet-deployment/security en prxovi1); sin revocar credenciales de servicio.
3. [Recuperación cifrada](PRIVATE-RECOVERY-20261221.md) PASS local + copia prxovi1; backup completo, artefactos, restore de servicio y PBS pendientes. PBS-BCK2TB .242:8007 inaccesible, único job backup-c61c1a43-6f8a disabled para 250,251, 01:00; no reactivar sin política. Hora host sincronizada CET.
4. Arranque real controlado y CI-05 promoción formal, CI-06 retirada aparte. No reiniciar host, no mover GPU ni parar SKYDEV sin autorización. Jarvis, cuotas LAB, separación IoT, renumeración y arquitectura multisede diferidas.

## 2026-12-22 — Aceptación de accesos desde el agente

Validación funcional de accesos por Herminio CT274 desde sesión reutilizada (operador cree que desde móvil): cargó las cinco skills, usó credenciales existentes sin mostrarlas, consultó ambos Proxmox HTTPS con CA, MikroTik (HTTP 200 identidad/recurso), phpIPAM (2 secciones), NPM (11 proxies, 10 habilitados), modelo qwen4-base /models, Git ls-remote OK, QMD status (0 documentos/colecciones/índice) y Office list_resources (responde, vacío). Dos fallos locales de indexación de tupla y tercer intento exitoso; comprobación MikroTik adicional por formato objeto vs lista. 89.9 s de la petición de verificación a respuesta final, no benchmark. No escrituras remotas ni prueba push, ni prueba exhaustiva de permisos; se guardaron dos respuestas de diagnóstico local. Lectura funcional PASS, eficiencia REVIEW. Reutilizó contexto anterior a actualización MEMORY y dijo MEDIA/CHAT no disponibles; verificar en sesión nueva, no atribuirlo a configuración sin prueba. Origen móvil probable según operador, no demostrado por el export; chat básico aceptado por operador, push/aprobaciones todavía sin prueba de nueva instalación. Visión de sesión anterior: 115 s total, dos llamadas adicionales ~36 s cada una después de descripción inicial; calidad/eficiencia REVIEW. No almacenar export de chat/foto ni datos privados en Git.

Operador acepta funcionalidad y difiere optimización a SKYDEV. La prueba de acceso en lectura queda cerrada; verificar nueva sesión/autoconocimiento y las funciones de autorización móvil por separado. No regenerar tokens ni repetir auditoría sin causa.
