# SKY-IPAM01 — Auditoría y conciliación de inventario (Proxmox ↔ phpIPAM ↔ GitHub)

Fecha: 2026-12-17 (UTC). Estado: auditoría de solo lectura completada. No se modificó inventario ni infraestructura.
Entrada para HERMES-INSTALL01 (guía maestra: `research/SKYNET-CLEAN-INSTALL-MASTER-20261217.md`).

## 1. Alcance y método

- Proxmox: herramientas MCP `mcp__proxmox_skynet__proxmox_*` (nodo único `prxsky1`, PVE 9.2.26, standalone, 192.168.0.245). 16 invitados (5 VM, 11 LXC) + nodo.
- phpIPAM: API REST `https://ipadm.pika.com.es/api/herminio/` (API 1.9.1), solo GET: `sections/`, `subnets/`, `devices/`, `addresses/all/`. Credencial por fichero de cabeceras protegido; nunca volcada a logs. DNS verificado sin `--resolve` desde CT251: resuelve a 192.168.0.198 (NPM); `--resolve` solo como contingencia.
- GitHub: repo `Pikatchupi/Skynet` rama `main` (acceso directo desde CT251, `/opt/skynet-repo`, deploy key `github-skynet`). Contraste con la guía maestra §2 (inventario de partida).
- Sondas ICMP de verificación (solo lectura): 192.168.0.161, .162, .164, .198, .200, .242, .245, .254.
- Evidencia cruda en `/root/SKY-IPAM01/data/` (JSON de phpIPAM, inventario Proxmox, `reconciliation.json`).

## 2. Inventarios

### 2.1 Proxmox prxsky1 (fuente de verdad operativa)

| VMID | Nombre | Tipo | Estado | IP | MAC | Pool |
|---|---|---|---|---|---|---|
| — | prxsky1 (nodo) | nodo | running | 192.168.0.245 | — | — |
| 100 | ovol8vm01 | VM | stopped | (sin IP estática) | bc:24:11:8d:14:65 | — |
| 102 | searxng | LXC | running | 192.168.0.168 | bc:24:11:c0:cd:fd | INFRA-PROD |
| 103 | w11ov1 | VM | running | (guest) | bc:24:11:32:9a:0b | SKYNET-LAB |
| 205 | SKYNECITO | VM | running | (guest) | bc:24:11:12:9a:13 | INFRA-PROD |
| 250 | llama-cpp | LXC | running | 192.168.0.164 | bc:24:11:78:02:6f | INFRA-PROD |
| 251 | hermes-agent | LXC | running | 192.168.0.165 | bc:24:11:8a:db:e3 | INFRA-PROD |
| 252 | openwebui | LXC | stopped | 192.168.0.172 (config) | bc:24:11:9f:a1:0f | INFRA-PROD |
| 253 | vision-lfm | LXC | running | 192.168.0.167 | bc:24:11:b1:10:96 | — |
| 254 | ragflow | VM | stopped | (sin IP estática) | bc:24:11:71:a2:9e | — |
| 255 | haystack | LXC | running | 192.168.0.170 | bc:24:11:b3:12:e7 | — |
| 256 | tei | LXC | running | 192.168.0.171 | bc:24:11:34:d5:81 | — |
| 257 | openwebui-clean | LXC | running | 192.168.0.166 | bc:24:11:33:94:3b | — |
| 258 | codex-agent | VM | running | (guest) | bc:24:11:38:39:87 | — |
| 259 | forage | LXC | running | 192.168.0.173 | bc:24:11:e5:33:71 | — |
| 260 | skynet-office | LXC | running | 192.168.0.174 | bc:24:11:5b:e3:5d | — |
| 900 | hermes-test | LXC | stopped | DHCP (histórico .0.7) | bc:24:11:9b:a7:8d | SKYNET-LAB |

Almacenamiento: local 37.2%, tank-sata01 4.8%, tank-sata02 3.0%, tank-sata03 3.8%, tank-fikwot-vms 14.2%, tank-fikwot-rag 2.2%, local-lvm 4.8%, PBS-BCK2TB `status: unknown`.

### 2.2 phpIPAM (app herminio)

- Secciones: 1 Skynet (Oviedo), 3 Trilinet (Gijon).
- Subredes: 16, todas con `sectionId` correcto (9→sec 1 Red Ovi 192.168.0.0/24; 8→sec 3 Red Jogin 192.168.1.0/24) y gateway device (9→MikrotikOvi, 8→MikrotikJg). Pools DHCP: 10 (0.0/27) y 12 (1.0/27). Subdivisiones: TVs (0.64/27, 1.64/27), Equipos y VMs (0.96/27), Equipos (1.96/27), Tasmota (0.128/28, 1.128/28), Impresoras (0.144/28, 1.144/28), IA (0.160/27), Servicios (0.192/27), Infra (0.240/28, 1.240/28).
- Dispositivos: 1 MikrotikOvi (sin IP), 2 MikrotikJg (IP 192.168.1.254).
- Direcciones: 51. `lastSeen` universal = epoch 1 (nunca hubo descubrimiento efectivo; scanAgent solo en subredes 10 y 16). Ninguna dirección tiene `deviceId` salvo 1.254.

### 2.3 GitHub (guía maestra §2)

Inventario de partida declarado: prxsky1/250 Basalt, 251 Hermes, 253 Vision Bridge, 255 Haystack, 256 TEI, 257 Open WebUI, 259 "Hound/Donsetch", 260 "Open Terminal"; prxovi1/107,110 NPM+phpIPAM; PBS-BCK2TB inaccesible; "CT252 y otros recursos: clasificar tras auditoría".

## 3. Hallazgos

Leyenda: **C** = discrepancia confirmada · **V** = requiere comprobación adicional · **OK** = consistente. Una máquina apagada no se marca como obsoleta.

### 3.1 Confirmadas (C)

1. **C1 — Bloque IA/infraestructura 192.168.0.160/27 mayoritariamente no registrado.** Existiendo y con IP estática en Proxmox, sin registro en phpIPAM: 0.164 llama-cpp (CT250, endpoint de inferencia real), 0.165 hermes-agent (CT251), 0.166 openwebui-clean (CT257), 0.167 vision-lfm (CT253), 0.170 haystack (CT255), 0.172 openwebui (CT252, detenido), 0.173 forage (CT259), 0.174 skynet-office (CT260).
2. **C2 — Nodo prxsky1 (192.168.0.245) no registrado** pese a existir la subred "Infra" 192.168.0.240/28.
3. **C3 — Registro 0.161 "ollama" incoherente.** MAC bc:24:11:07:d4:c6 no corresponde a ningún guest de prxsky1; ICMP sin respuesta; el endpoint de inferencia real es 0.164 (CT250, MAC bc:24:11:78:02:6f). Registro probablemente obsoleto y con IP incorrecta para "ollama".
4. **C4 — Registro 0.162 "openwebui" incoherente.** Sin MAC; ICMP sin respuesta; no coincide con CT252 (0.172) ni CT257 (0.166). Probablemente obsoleto.
5. **C5 — Gateway de Oviedo mal nombrado.** 192.168.0.254 aparece como "MikrotikJG / Router Gijon" sin vincular a ningún dispositivo, mientras la subred 9 (Red Ovi) tiene como gateway device a MikrotikOvi (dispositivo 1, sin IP). Contradicción interna de phpIPAM: la puerta de enlace de la red de Oviedo no puede ser el router de Gijon.
6. **C6 — Hostnames duplicados dentro de la misma subred.** "Enderwire" en 1.145 y 1.155; "CR10" en 1.146 y 1.156 (pares LAN+WLAN con MAC distinta). Duplicidad de nombre en la subred 1.144/28.
7. **C7 — Nombres divergentes Proxmox ↔ guía maestra.** CT259 se llama `forage` en Proxmox pero la guía lo llama "Hound/Donsetch"; CT260 se llama `skynet-office` pero la guía lo llama "Open Terminal".
8. **C8 — Datos de descubrimiento inexistentes.** `lastSeen` epoch 1 en las 51 direcciones; scanAgent desactivado en 14 de 16 subredes. phpIPAM no puede aportar evidencia de actividad; no es fuente infalible (coincide con advertencia de la guía §5).

### 3.2 Requieren comprobación adicional (V)

1. **V1 — MAC de w11ov1 (VM 103).** phpIPAM 0.111 tiene MAC 1b:c2:41:13:29:ab (localmente administrada); Proxmox NIC virtio bc:24:11:32:9a:0b. Posible MAC spoofing del guest o registro antiguo. Verificar en el guest Windows.
2. **V2 — "Skynecito" (VM 205) vs registros Skynecito_L/_w (1.100/1.101).** La VM está en prxsky1 (red Oviedo 0.0) pero los registros phpIPAM están en la red de Gijon (1.0) sin MAC. ¿Dos equipos distintos o registros mal ubicados? Verificar en sitio.
3. **V3 — PBS prxbckov (0.242).** ICMP responde, pero el storage PBS-BCK2TB figura `unknown` y la guía indica tarea de backup deshabilitada. La máquina no está obsoleta; el problema es de conectividad/configuración del storage. Verificar servicio PBS y credenciales del storage.
4. **V4 — 0.161/0.162 sin respuesta ICMP.** Podrían ser VM detenidas de prxovi1 (no inventoriable con el acceso actual) antes de darlas por obsoletas. Verificar en prxovi1.
5. **V5 — Registros 0.193–0.202 (traccar, immich, Guacamole, wordpress, RustDesk, Nginx/NPM, Filebrowser, phpipadm, sftpgo, haov01).** MACs Proxmox (bc:24:11:*) pero corresponden a prxovi1 (guía §2: VMIDs 107/110 = NPM y phpIPAM). Fuera del alcance inventariable (MCP solo ve prxsky1). No obsoletos por definición.
6. **V6 — CT252 openwebui (detenido).** IP 0.172 no registrada; sustituido operativamente por CT257 (0.166). Candidato a baja tras auditoría, pero detenido ≠ obsoleto (datos en /opt/open-webui-data). Decisión pendiente del responsable.
7. **V7 — CT100 ovol8vm01 (detenido).** Registro 0.110 sin MAC; ISO OracleLinux aún montada; sin IP estática. CT histórico incompleto; clasificar en HERMES-INSTALL01.
8. **V8 — CT900 hermes-test (detenido).** DHCP, sin registro; histórico 0.7. CT de pruebas; mantener o retirar según decisión.
9. **V9 — CT254 ragflow (detenido).** Sin registro phpIPAM ni IP estática. No obsoleto por estar apagado.
10. **V10 — Dirección 0.254 vs dispositivo MikrotikOvi.** Confirmar identidad real del gateway de Oviedo en el propio router antes de renombrar el registro.

### 3.3 Consistentes (OK)

- 0.168 SearXNG = CT102 (IP y MAC exactas).
- 0.171 tei = CT256 (IP; falta MAC en phpIPAM: bc:24:11:34:d5:81).
- 0.190 codex-agent = VM258 (MAC exacta).
- 0.110 ovol8vm01 = VM100 (nombre/IP; sin MAC).
- 1.254 MikrotikJG = dispositivo 2 (gateway Red Jogin).
- Estructura de subredes y secciones coherente con la arquitectura de dos sedes (Oviedo 0.0 / Gijon 1.0); sin solapamientos reales entre subredes.
- Dispositivos físicos de Oviedo (TVs 0.65/0.66, Tasmota 0.129–0.142, impresoras 0.145/0.146) y de Gijon (1.x): sin contrapartida Proxmox esperable; OK.
- Nombres duplicados entre sedes (Mijita 0.130/1.130, Tas-* 0.x/1.x) con MACs distintas: dos dispositivos, no duplicado; sugerencia: sufijo de sede.
- Guía maestra §2 coincide con prxsky1 salvo C7 (nombres 259/260) y no lista VMs 100/103/205/254/258 (inventario parcial, asumible para su alcance).

## 4. Propuesta de correcciones (NO ejecutadas; requieren aprobación)

phpIPAM (escritura no verificada — la guía §F pide auditar permisos antes de reproducir acceso):

1. Alta de direcciones en subred 28 (IA) / 23 (Equipos y VMs) / 14 (Infra): 0.164 llama-cpp, 0.165 hermes-agent, 0.166 openwebui-clean, 0.167 vision-lfm, 0.170 haystack, 0.172 openwebui (marca "detenido/sustituido por 0.166"), 0.173 forage, 0.174 skynet-office, 0.245 prxsky1 (nodo). Incluir MAC y descripción con VMID.
2. Corregir 0.254: hostname MikrotikOvi, descripción "Router Oviedo", vincularlo al dispositivo 1 (previa verificación V10).
3. Marcar 0.161 y 0.162 como obsoletos o eliminarlos tras confirmar V4 en prxovi1.
4. Completar MAC del registro 0.171 (bc:24:11:34:d5:81) y del 0.110 (bc:24:11:8d:14:65) si se confirma identidad.
5. Resolver duplicados 1.145/1.155 y 1.146/1.156: mantener un registro por equipo o renombrar (p. ej. Enderwire-LAN/-WIFI) según política de DNS.
6. Registrar 0.242 prxbckov con nota "PBS; storage PBS-BCK2TB sin conexión — verificar servicio" (no borrar: V3).
7. Habilitar/auditar scanAgent y descubrimiento para poblar `lastSeen` (C8) — decisão del responsable.

Documentación GitHub:

8. Actualizar guía maestra §2: CT259 `forage` (antes "Hound/Donsetch") y CT260 `skynet-office` (antes "Open Terminal") tras confirmar con el responsable; añadir VMs 100/103/205/254/258 al inventario de partida o marcarlas como fuera de alcance.
9. Documentar el mecanismo de acceso a GitHub desde CT251 (hecho en este commit, §7 de la guía maestra).
10. Skill `phpipam-management` versionada en `skills/phpipam-management/SKILL.md` (este commit).

## 5. Clasificación de recursos históricos (pedido guía §2)

- CT252 openwebui: histórico/sustituido por CT257 → proponer baja tras revisión de datos (V6).
- CT100 ovol8vm01: histórico incompleto (ISO montada) → clasificar en HERMES-INSTALL01 (V7).
- CT900 hermes-test: pruebas → mantener detenido o retirar (V8).
- CT254 ragflow: detenido, sin registro → mantener hasta decisión (V9).
- VM103 w11ov1, VM205 SKYNECITO: operativas, con hallazgos V1/V2.

## 6. Evidencia

- `/root/SKY-IPAM01/data/proxmox_guests.json` — inventario Proxmox normalizado.
- `/root/SKY-IPAM01/data/phpipam_{sections,subnets,devices,addresses}.json` — respuestas API (GET 200).
- `/root/SKY-IPAM01/data/reconciliation.json` — matriz máquina a máquina.
- `/root/SKY-IPAM01/data/phpipam-api-docs.txt` — documentación API 1.9.1 extraída.
- Commit de este informe en `Pikatchupi/Skynet` rama main.

## 7. Límites de esta auditoría

- prxovi1 y PBS no son inventariables con el acceso actual (MCP solo expone prxsky1); sus registros se tratan como fuera de alcance, no como obsoletos.
- Escritura en phpIPAM no probada (solo GET). No se ejecutó ningún descubrimiento ni escaneo.
- Las VM con IP asignada por el guest (103, 205, 258) no expusieron IP en la configuración; 258 se verificó por MAC.
- Sin cambios en servicios, redes, inventario ni repos de datos.