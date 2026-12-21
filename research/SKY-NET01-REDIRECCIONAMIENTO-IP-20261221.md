> **HISTÓRICO — superado el 21/12/2026.** La ejecución real, inventario definitivo, pruebas y recuperación están en [SKY-NET01 cierre](../clean-install/SKY-NET01-CLOSURE-20261221.md). En particular, CT257 sí existía y se conservó; las afirmaciones de ausencia del MCP y C6/C7 no describen el estado real final. SKYDEV es la denominación definitiva del entorno anterior. No ejecutar el plan ni sus comandos como instrucciones actuales.

# SKY-NET01 — Reorganización de direccionamiento IP (auditoría y plan)

Fecha: 2026-12-21 · Nodo: prxsky1 · Fase: **auditoría/planificación + baja CT264 ejecutada (autorizada 21/12)** — el resto de migraciones pendiente de aprobación del plan corregido
Evidencia cruda: `/root/SKY-NET01/data/` (capturas `*-20261221-live.json`: invitados PVE, DHCP, ARP, DNS estático, NPM, phpIPAM).

## 1. Inventario vivo actual (prxsky1)

| CT/VM | Nombre | IP actual | MAC (PVE/ARP) | onboot | GPU passthrough | Servicios verificados (probe 21/12) |
|---|---|---|---|---|---|---|
| CT250 | llama-cpp (Basalt) | 192.168.0.164 | bc:24:11:78:02:6f | true | sí | :8134 qwen4-base Basalt-Ada (HTTP 200 /health); :8080 **cerrado** (refs legacy en config CT251) |
| CT251 | hermes-agent | 192.168.0.165 | bc:24:11:8a:db:e3 | true | no | :9120 gateway, :9119 dashboard, :8181 QMD MCP |
| CT253 | vision-lfm | 192.168.0.167 | bc:24:11:b1:10:96 | true | no | :8080/:8081 (LFM + Qwen compression) |
| CT259 | forage (Hound/DonSeTch) | 192.168.0.173 | bc:24:11:e5:33:71 | true | sí | :3672 forage (401), :8765 donsetch-mcp (404 raíz) |
| CT260 | skynet-office (viejo) | 192.168.0.174 | bc:24:11:5b:e3:5d | true | no | :8000 open-terminal.service 0.19.2 (404 raíz) |
| CT261 | comfyui | 192.168.0.175 | bc:24:11:73:b8:7d | false | sí | :8188 detenido dentro del CT |
| ~~CT264~~ | ~~trili-tomates~~ | ~~192.168.0.163~~ | — | — | — | **BAJADO 21/12** — ver `SKY-TRILI02-BAJA-CT264-20261221.md`; .163 libre |
| CT270 | skynet-knowledge | 192.168.0.176 | bc:24:11:d3:38:1f | false | sí | :8181 QMD MCP (405 /mcp) |
| CT271 | skynet-office | 192.168.0.177 | bc:24:11:d2:cd:55 | true | no | ninguno detectado |
| CT272 | skynet-inference (Basalt nuevo) | 192.168.0.178 | bc:24:11:fb:f4:c9 | false | no (config) | ninguno; **no arrancar Basalt** |
| VM100 | ovol8vm01 | 192.168.0.110 (estática, parada) | bc:24:11:8d:14:65 | — | — | parada |
| VM103 | w11ov1 | 192.168.0.111 | bc:24:11:32:9a:0b | — | — | Windows MCP :10002 (sin cambios) |
| VM205 | SKYNECITO | 192.168.0.10 | bc:24:11:12:9a:13 | — | — | sin cambios |

Bajas confirmadas fuera de PVE (no aparecen en `list_guests`): CT102, CT252, VM254, CT255, CT256, VM258, CT900 y **CT264 trili-tomates (baja 21/12, SKY-TRILI02)**. **CT257 (openwebui-clean) tampoco existe en PVE** (ver C7).

## 2. Asignación objetivo y huecos

| IP | Objetivo | Estado actual |
|---|---|---|
| .161 | CT272 Inference | libre (ARP silencioso; registro phpIPAM obsoleto "Ollama") |
| .162 | CT270 Knowledge | libre (registro phpIPAM obsoleto "Open WebUI") |
| .163 | Reservada Agent | **libre** (CT264 baja 21/12 — C1 resuelto) |
| .164 | Reservada Chat | ocupada por CT250 (migrará a .171) |
| .165 | Reservada Media | ocupada por CT251 (migrará a .173, al final) |
| .166 | CT271 Office | libre-ish (ARP residual CT257 + proxy NPM huérfano, C6) |
| .167–.170 | Reserva | .167 ocupada por CT253 (migrará a .177); .168/.169/.170 libres (ARP residual) |
| .171 | CT250 Basalt | libre (ARP residual CT256 + registro phpIPAM sin descripción) |
| .172 | Reserva Knowledge | libre |
| .173 | CT251 Hermes | ocupada por CT259 (migrará a .178) |
| .174 | CT257 OpenWebUI | ocupada por CT260 (migrará a .176); **CT257 no existe (C7)** |
| .175 | CT261 ComfyUI | **sin cambio** |
| .176 | CT260 Office | ocupada por CT270 (migrará a .162) |
| .177 | CT253 Vision LFM | ocupada por CT271 (migrará a .166) |
| .178 | CT259 Hound/Forage | ocupada por CT272 (migrará a .161) |

Subred phpIPAM afectada: **ID 28 "IA" = 192.168.0.160/27** (.160–.191). Huecos libres tras la migración: .179–.189 y .191. El pool DHCP (subred 10) es .0/27 y **no hay reservas ni leases en .160–.191** → zona estática, sin riesgo de asignación dinámica.

## 3. Conflictos detectados

- **C1 — RESUELTO (21/12).** CT264 trili-tomates dado de baja definitiva: parada limpia vía MCP, destrucción manual por el operador en Web UI PVE (el gate de aprobación bloqueó la vía API y se desestimó reintentarla). Registros eliminados y verificados: DNS `*1D`, phpIPAM id 73, NPM host 17. .163 libre. Detalle: `SKY-TRILI02-BAJA-CT264-20261221.md`.
- **C2 — CT250 Basalt en .164 (servicio activo, backend de inferencia de Herminio)**: destino .171. La migración exige reinicio del CT → **interrupción temporal del backend de inferencia para todos los consumidores (incluida la sesión del agente)**. Requiere procedimiento independiente con script de parche preinstalado (ver §6).
- **C3 — Ciclo .176/.174**: CT270 (.176→.162) debe liberar .176 antes de que CT260 ocupe .176.
- **C4 — Ciclo .177/.167**: CT271 (.177→.166) debe liberar .177 antes de que CT253 ocupe .177.
- **C5 — Ciclo .178/.173**: CT272 (.178→.161) debe liberar .178 antes de CT259 (.173→.178); CT259 debe liberar .173 antes de CT251 (.165→.173, **último**).
- **C6 — .166 residual**: entrada ARP obsoleta (bc:24:11:33:94:3b = MAC antigua de CT257) y **NPM host 9 `ia.pika.com.es` → .166:8080 con backend muerto** (CT257 eliminado). Si CT271 llega a .166, `ia` proxyaría al office. Decisión: eliminar o reapuntar el proxy (D2).
- **C7 — CT257/OpenWebUI no existe**: el plan asigna .174 a "CT257 OpenWebUI" pero el contenedor fue eliminado de PVE; OpenWebUI no está desplegado en ningún nodo. Decisión: desplegarlo después (contenedor nuevo) o dejar el hueco libre (D3).
- **C8 — Duplicado N1 `remote.pika.com.es`**: `*B` → .158 (Rust) y `*12` → .165 (CT251). Al migrar CT251, actualizar `*12` → .173 o decidir cuál se conserva (D4).
- **C9 — `hermes.pika.com.es` sin registro DNS interno**: se sirve vía NPM (host 10 → .165:9120); probablemente resuelve por wildcard público. Al migrar CT251: NPM host 10 → .173:9120 y decidir si se añade registro interno.

## 4. Registros residuales de bajas definitivas

| Origen | CT102 | CT252 | VM254 | CT255 | CT256 | VM258 | CT900 |
|---|---|---|---|---|---|---|---|
| DNS estático MikroTik | — | — | — | — | — | — | — |
| DHCP (reservas/leases) | — | — | — | — | — | — | — |
| phpIPAM | **id 54 .168 "SearXNG"** (MAC c0:cd:fd) | — | — | — | **id 62 .171** (sin desc.) | **id 65 .190 "Agente Codez"** (MAC 38:39:87) | — |
| ARP router (dinámico, envejecerán) | .168 stale | .172 failed | .169 stale | .170 stale | .171 stale | .190 stale | — |

DNS estático y DHCP: **sin residuos** de las bajas. Limpiezas pendientes (fase 2, con aprobación): borrar phpIPAM ids 54/62/65; corregir MAC obsoleta de .161 (id 44: bc:24:11:07:d4:c6, no corresponde a ningún invitado actual) y MAC errónea de .111 (id 45: 1b:c2:41:13:29:ab ≠ real bc:24:11:32:9a:0b); revisar id 55 (.110, VM100 parada). Opcional: purgar ARP residuales del router. Config CT251: MCP `skynet-knowledge` → .170:1417 (muerto, ya `enabled: false`) y providers legacy .164:8080 (puerto cerrado) — candidatos de limpieza (D5).

## 5. Dependencias por IP

### 5.1 config.yaml de CT251 (hermes-agent)
| Referencia | Uso | Destino tras migración |
|---|---|---|
| .164:8134/v1 (línea 2662) | provider principal qwen4-base | .171:8134 (tras CT250) |
| .164:8080/v1 (líneas 2529/2536) | providers "Qwen Local"/"GPTOSS Local" (puerto muerto, legacy) | .171:8080 o limpiar (D5) |
| .167:8080/v1 (2627/2649/2655) | vision LFM + provider | .177:8080 (tras CT253) |
| .167:8081/v1 | Qwen Compression 4B | .177:8081 (tras CT253) |
| .165:8181/mcp | QMD MCP (auto-referencia) | .173:8181 (al migrar CT251) |
| .170:1417/mcp/ | skynet-knowledge MCP (muerto, disabled) | limpiar o reapuntar a CT270 (D5) |
| .111:10002/mcp, .245:8006 | Win11 MCP, Proxmox MCP | sin cambio |

### 5.2 NPM (127.0.0.1:81 vía .198)
| Host | Backend actual | Acción en migración |
|---|---|---|
| 10 `hermes.pika.com.es` | .165:9120 | → .173:9120 al migrar CT251 (C9) |
| 9 `ia.pika.com.es` | .166:8080 (muerto) | eliminar/reapuntar (C6/D2) |
| ~~17~~ `trili.pika.com.es` | — | **eliminada 21/12 (baja CT264)** |
| 14 `ipadm.pika.com.es` | .200:80 | sin cambio (phpIPAM ya en .200) |

### 5.3 DNS estático MikroTik
`*1C skynet-inference` .178→.161 (CT272); `*18 skynet-knowledge` .176→.162 (CT270); `*1B skynet-office` .177→.166 (CT271); `*12 remote` .165→.173 (CT251, ver C8/D4); `*17 comfyui` .175 sin cambio; `*2 npm` .198 sin cambio.

### 5.4 Servicios por IP (a re-verificar tras migración)
.164:8134 Basalt/qwen4-base · .165:9120/9119/8181 Hermes+QMD · .167:8080/8081 vision · .173:3672/8765 forage+donsetch-mcp · .174:8000 open-terminal · .175:8188 comfyui (parado) · .176:8181 QMD (CT270).

## 6. Orden de ejecución propuesto (sin colisiones)

**Ola 0 — Preparación (reversible):** capturas previas ya en `/root/SKY-NET01/data/` + este documento versionado; preinstalar en CT251 scripts de parche para CT250 (.164→.171 en config al responder :8134 en .171) y para la conmutación de CT251; confirmar ventana con el operador.

**Ola 1 — destinos libres (sin prerequisitos):**
1. CT272 .178→.161 (PVE net0 + reinicio; **no arrancar Basalt**; DNS `*1C`; phpIPAM id 72).
2. CT270 .176→.162 (PVE + reinicio; QMD :8181 vuelve en .162; DNS `*18`; phpIPAM id 68).
3. CT271 .177→.166 (PVE + reinicio; DNS `*1B`; phpIPAM id 71; resolver C6/D2 antes o después).
4. **CT250 .164→.171** (PVE + reinicio = interrupción de inferencia; script parche preinstalado actualiza config CT251 en cuanto :8134 responde en .171; recarga de gateway si procede; verificar /health). *Mini-ventana aislada, con confirmación del operador (D6).*

**Ola 2 — tras liberarse los destinos:**
5. CT260 .174→.176 (tras CT270; open-terminal :8000).
6. CT253 .167→.177 (tras CT271; actualizar config CT251 .167→.177).
7. CT259 .173→.178 (tras CT272; forage :3672 / donsetch-mcp :8765).

**Ola 3 — último, procedimiento independiente:**
8. CT251 .165→.173 (tras CT259; script preinstalado + disparo del operador, sin depender de la sesión activa; actualiza auto-referencia .165→.173, NPM host 10, DNS `*12`; sesión se reanuda en .173).

**Limpieza fase 2 (con aprobación):** registros trili ya eliminados (baja 21/12); pendientes: phpIPAM ids 54/62/65 + MACs .161/.111; NPM host 9; ARP residuales del router; config CT251 legacy (D5).

### Verificación por paso
Ping/ARP de la nueva IP · probe de puertos de servicio (:8134 /health, :8181, :3672, :8765, :8000, :9120) · resolución DNS/NPM del nombre correspondiente · coherencia phpIPAM · inventario PVE (`list_guests`) sin IPs duplicadas.

### Rollback
Por paso: revertir `net0` a la IP original capturada + reinicio del CT; restaurar registro DNS/NPM/phpIPAM desde las capturas `*-pre` de `/root/SKY-NET01/data/`. Alcance global: las capturas de ola 0 permiten revertir cualquier combinación; los cambios de PVE son siempre `update_container_config` (reversibles) y no tocan disco/datos.

## 7. Decisiones pendientes del operador

- **D1. RESUELTA (21/12).** Baja definitiva de CT264 ejecutada por el operador; .163 libre para la reserva "Agent".
- **D2.** NPM host 9 `ia.pika.com.es` (.166:8080 muerto): ¿eliminar o reapuntar?
- **D3.** .174 "CT257 OpenWebUI": ¿desplegar OpenWebUI después o dejar hueco libre?
- **D4.** Duplicado `remote.pika.com.es` (*B .158 Rust vs *12 .165 CT251): ¿cuál se conserva?
- **D5.** Config CT251 legacy (providers .164:8080, MCP .170:1417): ¿limpiar ahora o después?
- **D6.** CT250: ¿ejecutar su migración como mini-ventana aislada al principio (interrumpe la inferencia del agente ~1–3 min) o al final, tras la conmutación de CT251?

## 8. Restricciones respetadas en esta fase

Solo lectura durante la auditoría: PVE (`list_guests`/`get_container`), MikroTik (GET REST API), phpIPAM (GET API), NPM (GET API), probes TCP/HTTP pasivos. Única modificación autorizada: baja de CT264 (21/12). Sin SSH a invitados de producción, sin exec de invitados, sin arranques de servicios GPU, sin instalar paquetes ni modificar credenciales. CT272 (Basalt nuevo) permanece sin arrancar.

## Anexo A — Plantillas de comandos por paso (ejecutar solo bajo aprobación)

Acceso (skills mikrotik-management / phpipam-management / npm-management):
- MikroTik: `curl --cacert ~/.hermes/secrets/skynet-ca.crt --netrc-file ~/.hermes/secrets/mikrotik-oviedo.netrc https://192.168.0.254:445/rest/...`
- phpIPAM: `curl --resolve ipadm.pika.com.es:443:192.168.0.198 -H @~/.hermes/secrets/phpipam.header https://ipadm.pika.com.es/api/herminio/...`
- NPM: `curl -H @~/.hermes/secrets/npm.header https://npm.pika.com.es/api/nginx/...`
- PVE: MCP `proxmox_update_container_config` (net0) + `control_container_power`; nunca exec de invitados. El MCP **no tiene operación destroy**; bajas de invitados = Web UI del operador o API REST con aprobación explícita.

1. **IP en PVE**: `proxmox_update_container_config(vmid, net0="bridge=vmbr0,ip=<NUEVA>/24,gw=192.168.0.254,hwaddr=<MAC>,type=veth")` → `control_container_power(vmid, reboot)`.
2. **DNS estático**: `PUT /rest/ip/dns/static/<.id>` con `{"address":"<NUEVA>"}` (objetivo: *1C→.161, *18→.162, *1B→.166, *12→.173 según D4).
3. **phpIPAM**: `PUT /api/herminio/addresses/<id>/` con `{"ip":"<NUEVA>","description":"<desc>"}`; ids a confirmar de `phpipam-all-20261221-live.json` antes de escribir (p. ej. .161 id 44 "Ollama" obsoleto, .171 id 62 sin desc.).
4. **NPM**: `PUT /api/nginx/proxy-hosts/<id>` con `forward_host` nuevo (host 10 hermes → .173 al migrar CT251).
5. **Config CT251**: parches .164→.171, .167→.177 y auto-ref .165→.173 mediante script preinstalado en ola 0, aplicado en cuanto el servicio destino responde.
6. **Verificación por paso**: ping/ARP de la nueva IP · probe del puerto de servicio · DNS/NPM · phpIPAM · `list_guests` sin IPs duplicadas.