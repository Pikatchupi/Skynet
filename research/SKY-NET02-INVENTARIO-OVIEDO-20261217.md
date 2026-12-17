# SKY-NET02 — Revisión y actualización del inventario de red de Oviedo

Fecha: 2026-12-17 (UTC). Estado: análisis completo; cambios PROPUESTOS pendientes de aprobación humana. No se escribió nada en phpIPAM ni en MikroTik. Alcance exclusivo Oviedo (192.168.0.0/24).

Reutiliza SKY-IPAM01 (`SKY-IPAM01-CONCILIATION-20261217.md`) y SKY-NET01 (`SKY-NET01-MIKROTIK-OVIEDO-20261217.md`). No se repitió el aprendizaje de APIs.

## 1. Fuentes y evidencia (capturadas hoy, solo lectura)

| Fuente | Endpoint | Resultado |
|---|---|---|
| phpIPAM | `addresses/all/`, `subnets/`, `devices/`, `sections/` | 200; 51 direcciones (30 Oviedo, 21 Gijón) — idéntico a SKY-IPAM01 |
| MikroTik Oviedo | `ip/arp` (64), `ip/dhcp-server/lease` (29), `ip/dhcp-server/network`, `ip/address`, `ip/dns/static` (20), `system/resource` | 200 todos; hAP ax^2 |
| Proxmox | MCP `proxmox_list_guests` | 16 invitados, estados idénticos a SKY-IPAM01 (12 running, 4 stopped) |
| OUI | api.macvendors.com | 00:E0:4C Realtek · 6C:1F:F7 Ugreen · C0:95:CF Amazon · F0:12:04 IEEE RA · A8:B8:E0 Changwang · 08:BF:B8 ASUS · 3C:6A:9D Dexatek · E8:F6:0A / D4:8A:FC Espressif · BC:24:11 Proxmox |

Evidencia cruda: `/root/SKY-NET02/data/` (JSON originales + `reconciliation_sky_net02.json` + `MANIFEST.md`).

Regla aplicada (heredada): ninguna IP se da por obsoleta solo por no responder ping; se clasifica por evidencia convergente (ARP + lease + reservas + registros + fuente).

## 2. Hallazgos nuevos (vs SKY-NET01)

1. **0.133 KeyLight** — lease bound nuevo (3C:6A:9D, Dexatek, comment DHCP "KeyLight"). No figuraba en SKY-NET01. Caería en subred Tasmota 0.128/28 pero no está registrado en phpIPAM.
2. **0.156 CR10-WLAN** — reserva DHCP en Oviedo (DC:84:03:A6:5C:25, MAC local/administrada, waiting) sin registro phpIPAM. Es la interfaz WLAN del CR10 cuyo par LAN está en 0.146 (CR10L). Equivalente en Oviedo del duplicado LAN/WLAN de Gijón (C6).
3. **ARP residuales con MACs de equipos conocidos** (caché envejecida, NO hosts activos): 0.2 = haov01 (0.202), 0.5 = toshS1 (0.65), 0.7 = Tas-sky (0.131), 0.8 y 0.169 = CT254 ragflow, 0.9 y 0.12 = VM258 codex-agent, 0.59 = toshH1 (0.66), 0.172 = CT257 openwebui-clean (MAC de 0.166, anomaly ya noted en N9/SKY-NET01). Ninguna requiere acción de inventario.
4. **Identidad OUI de equipos activos sin registro**: 0.3 Realtek (chip cableado), 0.11 Ugreen, 0.44 Amazon ( Echo/FireTV?), 0.241 Changwang (DNS `nas` → NAS), 0.245 ASUS (NIC del nodo prxsky1), 0.225 OUI Proxmox (DNS secundario, hipótesis prxovi1 N5).
5. **N4 persiste y se Precisa**: 0.242 prxbckov — ARP vivo f0:12:04:61:98:8b (OUI IEEE Registration Authority, típico de MAC administrada/virtual) vs reserva DHCP y phpIPAM d4:3d:7e:f1:8b:83. O la MAC de la PBS cambió, o hay otro equipo usando 0.242. Requiere verificación en sitio.
6. **0.110 ovol8vm01 confirmado en vivo**: ARP muestra bc:24:11:8d:14:65 = MAC de CT100. El registro phpIPAM (sin MAC) es correcto y completible.

## 3. Resoluciones de discrepancias anteriores

| Ref | Estado | Evidencia |
|---|---|---|
| V1/N7 — MAC w11ov1 0.111 | **Resuelto** | phpIPAM 1b:c2:41:13:29:ab incorrecta; ARP + lease DHCP + Proxmox convergen en bc:24:11:32:9a:0b. IP por reserva estática DHCP (comment `w11ov01`, atención a la 'o' extra en el comment). |
| V10/N11/C5 — 0.254 | **Confirmado erróneo, sigue pendiente de corrección** | phpIPAM registra 0.254 como "MikrotikJG / Router Gijon"; el router de Oviedo (0.254, gateway/DHCP/DNS de la LAN) tiene dispositivo propio (id 1, MikrotikOvi) sin IP. |
| V4 — 0.161/0.162 | **Sin evidencia nueva** | Sin ARP ni lease. Candidatos a obsoletos, baja condicionada a confirmación en prxovi1. |
| V2/N8 — Skynecito | **Parcial** | VM205 SKYNECITO en Oviedo 0.10 (lease bound, MAC Proxmox). Reservas Oviedo 0.100 Skynecito-wlan / 0.101 Skynecito LAN con MACs distintas (equipos físicos homónimos, waiting). Registros Gijón 1.100/1.101 fuera de alcance. |
| C1 | **Confirmado y ampliado** | Bloque 0.164–0.174 + 0.225 + 0.241 + 0.245 + IoT/reservas sin registro (tabla §4). |
| C8 | **Sin cambio** | lastSeen epoch 1 en todas; scanAgent sin habilitar. Decisión del responsable. |
| N1 | **Persiste** | `remote.pika.com.es` → A 0.158 ("Rust") + A 0.165 (CT251). 0.158 sin lease, sin ARP, sin registro phpIPAM (RustDesk registrado en 0.197). |
| N2 | **Persiste** | `endert` y `cr10t` → ambos 0.137; phpIPAM dice 0.135 Tas-enderwire (sin ARP/lease) y 0.136 Tas-CR10 (lease bound "Tasmota CR10"). Verificación en sitio necesaria. |
| N3 | **Sin cambio** | `tmts1`/`www.pika.com.es` vía upstream al parking del registrador; no son registros del router. |

## 4. Tabla consolidada de cambios propuestos (NO ejecutados)

Subredes phpIPAM: 9=Red Ovi 0.0/24 · 10=pool DHCP 0.0/27 · 14=Infra 0.240/28 · 19=TVs y Firesticks 0.64/27 · 23=Equipos y VMs 0.96/27 · 24=Tasmota 0.128/28 · 25=Impresoras 0.144/28 · 28=IA 0.160/27 · 29=Servicios 0.192/27.

### 4.1 ALTAS — bloques Proxmox (evidencia Proxmox + ARP/lease)

| IP | Hostname propuesto | Subred | MAC | Nota |
|---|---|---|---|---|
| 192.168.0.164 | llama-cpp | 28 IA | bc:24:11:78:02:6f | CT250, endpoint inferencia |
| 192.168.0.165 | hermes-agent | 28 IA | bc:24:11:8a:db:e3 | CT251 |
| 192.168.0.166 | openwebui-clean | 28 IA | bc:24:11:33:94:3b | CT257 |
| 192.168.0.167 | vision-lfm | 28 IA | bc:24:11:b1:10:96 | CT253 running (sin ARP: caché envejecida) |
| 192.168.0.170 | haystack | 28 IA | bc:24:11:b3:12:e7 | CT255 |
| 192.168.0.172 | openwebui | 28 IA | bc:24:11:9f:a1:0f | CT252 DETENIDO; sustituido por 0.166; registrar con nota (no baja: datos en /opt/open-webui-data) |
| 192.168.0.173 | forage | 28 IA | bc:24:11:e5:33:71 | CT259 |
| 192.168.0.174 | skynet-office | 28 IA | bc:24:11:5b:e3:5d | CT260 |
| 192.168.0.245 | prxsky1 | 14 Infra | 08:bf:b8:87:49:c2 | nodo Proxmox (OUI ASUS) |
| 192.168.0.225 | dns2-por-confirmar | 14 Infra | bc:24:11:52:b9:bc | DNS secundario DHCP; hipótesis VM prxovi1 (N5); nota "verificar" |
| 192.168.0.241 | nas | 14 Infra | a8:b8:e0:0a:24:19 | DNS `nas.pika.com.es`; OUI Changwang; nota "verificar modelo" |

### 4.2 ALTAS — equipos/IoT con evidencia de actividad (evidencia DHCP/ARP)

| IP | Hostname propuesto | Subred | MAC | Evidencia |
|---|---|---|---|---|
| 192.168.0.10 | SKYNECITO | 23 | bc:24:11:12:9a:13 | VM205, lease bound |
| 192.168.0.51 | FireTV-habi-Lan | 19 | c8:4d:44:34:56:ad | lease bound |
| 192.168.0.64 | Tasmota-Luz3 | 19 | d4:8a:fc:34:dd:07 | lease bound |
| 192.168.0.133 | KeyLight | 24 | 3c:6a:9d:19:19:88 | lease bound (nuevo) |
| 192.168.0.156 | CR10-WLAN | 25 | dc:84:03:a6:5c:25 | reserva waiting; par WLAN de CR10L 0.146 |
| 192.168.0.49 | FireTv-Salon-Lan | 19 | c8:4d:44:29:21:80 | reserva waiting |
| 192.168.0.50 | FireTV-salon-WLan | 19 | ec:8a:c4:d4:2a:c8 | reserva waiting |
| 192.168.0.52 | FireTV-habi-WLan | 19 | 10:09:f9:42:a4:15 | reserva waiting |
| 192.168.0.97 | TriliPC-lan | 23 | 54:e1:ad:19:98:b0 | reserva waiting |
| 192.168.0.100 | Skynecito-wlan | 23 | b8:08:cf:a1:6f:1c | reserva waiting |
| 192.168.0.101 | Skynecito-LAN | 23 | 8c:16:45:0d:64:82 | reserva waiting |
| 192.168.0.113 | NoteLore | 23 | 5a:70:2d:c4:16:a6 | reserva waiting (MAC local) |
| 192.168.0.115 | NothingKoldo | 23 | 2c:be:eb:52:d8:af | reserva waiting |

### 4.3 ALTAS condicionadas — dispositivos activos sin propietario identificado

Registrar SOLO si el responsable lo acepta (nombre provisional + nota "propietario por confirmar"):

| IP | MAC | OUI | Evidencia |
|---|---|---|---|
| 192.168.0.3 | 00:e0:4c:68:00:a5 | Realtek (chip cableado) | lease bound dinámico, ARP reachable |
| 192.168.0.6 | 9e:5a:a9:2e:b4:0c | MAC local (aleatorizada) | lease bound dinámico, ARP reachable |
| 192.168.0.11 | 6c:1f:f7:24:61:84 | Ugreen | lease bound dinámico, ARP reachable |
| 192.168.0.44 | c0:95:cf:f9:96:7c | Amazon | lease bound dinámico, ARP reachable (¿Echo/FireTV?) |

### 4.4 MODIFICACIONES (registros existentes)

| IP | Campo | Actual | Propuesto | Evidencia |
|---|---|---|---|---|
| 0.111 | mac | 1b:c2:41:13:29:ab | bc:24:11:32:9a:0b | ARP+lease+PVE (N7 resuelto) |
| 0.254 | hostname/desc/device | MikrotikJG "Router Gijon", sin device | MikrotikOvi "Router Oviedo", device 1 | SKY-NET01 N11/V10; C5 |
| 0.110 | mac | (vacía) | bc:24:11:8d:14:65 | ARP vivo + CT100 |
| 0.171 | mac | (vacía) | bc:24:11:34:d5:81 | ARP vivo + CT256 |
| 0.201 | mac | (vacía) | bc:24:11:26:fe:a1 | ARP vivo |
| 0.129 | mac | (vacía) | d4:8a:fc:31:fd:66 | lease bound |
| 0.136 | mac | (vacía) | d4:8a:fc:34:d3:69 | lease bound |
| 0.137 | mac | (vacía) | d4:8a:fc:25:c0:8f | lease bound (ojo N2 pendiente) |
| 0.145 | mac | (vacía) | d2:e8:10:41:f5:0c | reserva (MAC local) |
| 0.146 | mac | (vacía) | 1a:40:a5:0f:d9:de | reserva (MAC local) |
| 0.242 | note | — | añadir "N4: ARP vivo f0:12:04:61:98:8b ≠ reserva d4:3d:7e — verificar en sitio" | NO tocar la MAC hasta verificación |

### 4.5 BAJAS (condicionadas; no se ejecutan sin confirmación adicional)

| IP/registro | Motivo | Condición previa |
|---|---|---|
| 0.161 ollama | Sin ARP/lease/PVE; MAC de nadie; la inferencia real es 0.164 | Confirmar en prxovi1 que no es una VM detenida suya (V4) |
| 0.162 openwebui | Sin ARP/lease; no coincide con CT252 (0.172) ni CT257 (0.166) | Ídem |
| DNS `remote` → 0.158 | 0.158 sin lease/ARP/registro; RustDesk real en 0.197; duplicado con 0.165 | Decisión del responsable (¿alias deliberado de Hermes en 0.165? ¿registro obsoleto?) — escritura DNS, aprobación aparte |

### 4.6 CONSERVAR sin cambios

- 0.65 toshS1, 0.66 toshH1, 0.130 Mijita, 0.131 Tas-sky, 0.142 Tasmota-Prxbckov1, 0.168 SearXNG, 0.190 codex-agent: MAC/IP coinciden con evidencia viva.
- Bloque 0.193–0.202 (traccar, immich, Guacamole, wordpress, RustDesk, Nginx/NPM, Filebrowser, phpipadm, sftpgo, haov01): servicios de prxovi1, fuera del alcance inventariable con el MCP actual; NO obsoletos. 0.195/0.199 sin ARP = envejecimiento de caché.
- CT252/CT254/CT100/CT900 detenidos: no obsoletos por estar apagados (900 sin registro; decisión V8 pendiente del responsable).
- ARP residuales §2.3: no generan registros.
- Estructura de subredes/secciones y secciones Gijón: fuera de alcance, sin cambios.

## 5. Discrepancias pendientes que requieren intervención humana/en sitio

1. **N2**: `endert`/`cr10t` → 0.137 vs phpIPAM (Tas-enderwire 0.135 sin evidencia, Tas-CR10 0.136). Verificar en sitio qué MAC tiene cada impresora 3D.
2. **N4**: 0.242 prxbckov, conflicto de MAC (ARP f0:12:04 vs reserva d4:3d:7e).
3. **N1**: `remote` → 0.158+0.165; decisión sobre ambos registros DNS.
4. **Propietarios desconocidos**: 0.3, 0.6, 0.11, 0.44 (§4.3).
5. **V2**: registros Skynecito_L/_w en Gijón 1.100/1.101 (fase Gijón).
6. **C8**: habilitar/auditar descubrimiento scanAgent para poblar lastSeen.
7. **V6/V7/V8/V9**: decisiones sobre CT252, CT100, CT900, CT254 (mantener/retirar).

## 6. Límites

- Solo lectura en phpIPAM y MikroTik; ninguna escritura ejecutada. Las altas/modificaciones/bajas de §4 requieren aprobación (phpIPAM write no verificado; DNS router write verificado pero limitado a pruebas).
- prxovi1 y PBS no inventoriables con el MCP actual; sus registros se tratan como fuera de alcance.
- Gijón (1.0/24) excluido por restricción de alcance.