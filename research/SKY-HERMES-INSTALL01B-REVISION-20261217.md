# SKY-HERMES-INSTALL01B — Revisión y consolidación de HERMES-INSTALL01

Fecha: 2026-12-17 (UTC). Revisión documental y técnica sobre los commits 31fac3e y 6c7cdcd, con el repo sincronizado a f2dc148 (baseline CTX-COMP03-B aceptada).
Modo: solo lectura sobre infraestructura; escritura limitada a este repositorio. Sin reconstrucciones, reinicios ni cambios de configuración.

## 1. Correcciones y refinamientos al informe HERMES-INSTALL01

Re-verificación ejecutada en esta sesión con evidencia visible:

1. QMD K22-A — CONFIRMADO con evidencia de esta sesión: sha256 del store.js instalado = 3601654db4fb43b107b2989d384813cf5c84603fe29a4d6cf93836fb36e270d2; original npm = fe52319fad22f35114facd1808253908dfcc69faf8343bc33e3ab7449aa2b824 = EXPECTED_SHA del runner benchmark/qmd-k13h-quoted-passages-20261213.py (línea 23). Patch preservado: 127 líneas. Reconstrucción determinista mantenida: npm @tobilu/qmd@2.9.0 + patch del runner.
2. Backups — RE-VERIFICADO vía MCP: 1 solo job, id backup-c61c1a43-6f8a, enabled:false, schedule 01:00, mode snapshot, vmids 250/251/252, storage PBS-BCK2TB. 13/16 huéspedes sin respaldo se mantiene (lista unbacked previa). PBS-BCK2TB: la inspección directa falla con HTTP 403 (Datastore.Allocate) para el token MCP → el estado "unknown" del cluster NO puede resolverse desde Hermes; queda PENDIENTE de operador (pvesm status / pvesm list, §6).
3. VM205/VM258 en la guía — REFINADO: la tabla §2 de la guía maestra no los lista (afirmación correcta), pero el commit f4b48b4 ya menciona "VM254/VM258/VM100 reclasificados QEMU" → existen en historial git; la sección de inventario de la guía sigue incompleta también para VM254 y VM100. La corrección 6c7cdcd §6 cubre VM205/VM258; añadir VM254/VM100 queda como pendiente documental menor.
4. Unidad OpenSearch (CT255) — CORRECCIÓN: NO es una unidad custom. FragmentPath real = /usr/lib/systemd/system/opensearch.service (unidad del paquete deb). No hay nada custom que preservar; reconstrucción vía apt install opensearch + configuración del paquete. El fichero de 0 bytes generado por un scp fallido en la auditoría original no se preservó (correcto) y se elimina del workspace.
5. Acceso SSH a CT250/253/256/257/259/260/102 — CORRECCIÓN DE REDACCIÓN: no se intentó acceso SSH en la auditoría original; no se afirma ausencia de clave como hecho probado. Estado real: en ~/.ssh existen 5 claves (skynet-github, skynet-ingestion, hermes-test, skynet-tunnel, skynet-win11); ninguna está documentada en ~/.ssh/config con destino a esos huéspedes (skynet-tunnel de uso no documentado). Inspección interna = PENDIENTE, vía comandos de operador (§6).
6. CT256 TEI — AMPLIADO: se sondearon los 4 puertos documentados: 6380, 6381, 8080, 8081 → ninguno responde externamente (2026-12-17). El contenedor figura running con ~13.8 GiB RAM según MCP. Verificación interna pendiente (§6). ACTUALIZACIÓN INSTALL01-C: la inspección interna del operador muestra text-embeddings escuchando en 0.0.0.0:6381 y 192.168.0.171:6382 (reranker transitorio); ver research/HERMES-INSTALL01C-EVIDENCE-20261217.md.
7. Alcance de "auditoría completada" — ACOTADO: la inspección interna solo cubrió CT251 (local) y CT255 (SSH). Para el resto hay inventario Proxmox, sondas HTTP externas y documentación del repo. La conclusión "reconstruible desde GitHub" aplica a los componentes preservados; el resto queda pendiente explícito (§8).
8. Pipelines antiguos skynet-tecnico / skynet-tecnico-v2 — REFINADO: en CT255 viven pipelines/{skynet-agent-v2, skynet-tecnico, skynet-tecnico-v2, skynet-tecnico-v2.1} y pipelines-mcp/search_knowledge. En repo hay rag/agent/skynet-agent-v1|v1.1|v2, rag/haystack/hayhooks/skynet-tecnico-v2.1 (+tests) y search_knowledge en agent-v1. skynet-tecnico y skynet-tecnico-v2 no aparecen en git ls-files → solo existen en CT255. Son histórico sustituido por v2.1: decisión usuario = preservar o descartar explícitamente.

## 2. Revisión de artefactos preservados (31fac3e, 6c7cdcd)

Ficheros del commit 31fac3e (9): research/HERMES-INSTALL01-AUDIT-20261217.md, infra/systemd/{hermes-gateway,hermes-dashboard,skynet-qmd-mcp,hayhooks}.service, infra/nft/qmd-mcp.nft, infra/python/requirements-haystack.lock, research/artifacts/qmd-k22a/{README.md,store-js.patch}. Commit 6c7cdcd: 16 inserciones en la guía maestra.

- Secretos: scan sobre infra/ y research/artifacts/qmd-k22a/ limpio. Únicas coincidencias son falsos positivos (la palabra "tokens" en código JS del patch y assertions de modelo en infra/gpu/skynet-gpu-mode.sh). No hay claves, tokens ni material privado.
- Coherencia: hayhooks-mcp.service omitido a propósito (idéntico al ya preservado en rag/agent/skynet-agent-v1/, verificado por diff). Units con mtimes registrados en el informe (dashboard 2026-11-15, gateway 2026-12-10, qmd-mcp 2026-12-15).
- Suficiencia: NO suficiente aún para reconstrucción integral. Faltan: unidades y configs internas de CT250/253/256/257/259/260/102, skills/plugins de Hermes (~/.hermes/skills 17 categorías, 6 plugins — no están en git), configuración saneada de Hermes (solo estructura documentada; config.yaml contiene secretos y no se versiona), biblioteca 44 PDFs, modelos GGUF, lock de 115 paquetes de MinerU (§7), launcher C04G y audit-volume.py (solo hay documentación SKY-KNOWLEDGE01-C04G-*, no los scripts).
- Nuevo artefacto en este commit: infra/python/requirements-qmd-structure.lock (12 líneas, 11 paquetes, sin secretos) recuperado de CT255 /opt/haystack/experiments/qmd-structure/requirements.lock.

## 3. Matriz de trazabilidad por componente

> ACTUALIZACIÓN INSTALL01-D: el objetivo de migración se ha rectificado — 7 LXC nuevos agrupados por función, migración solo de componentes seleccionados y retiro de experimentos previa verificación de dependencias. Matriz actual→objetivo y receta de Basalt recuperada: research/HERMES-INSTALL01D-TARGET-ARCH-20261217.md. La matriz siguiente describe la ARQUITECTURA ACTUAL (evidencia INSTALL01-A/B/C).

Leyenda de estado: VALIDADO (verificado en vivo esta sesión o evidencia verificable en repo) / PRESERVADO (artefacto en git) / PENDIENTE / BLOQUEADO / HISTÓRICO (no reproducir).

| Componente | Procedimiento instalación | Versiones | Configuración | Dependencias | Datos | Modelos | Pruebas | Rollback | Carencias | Estado |
|---|---|---|---|---|---|---|---|---|---|---|
| PVE prxsky1 | — (host existente) | PVE 9.2.26, kernel 7.0.14-28-pve | cluster standalone; 8 stores | — | — | — | — | — | PBS-BCK2TB 403 vía MCP | VALIDADO (inventario) |
| CT250 Basalt | checkpoint CTX128 (histórico, contrastar) | llama.cpp :8134 activo | config interna pendiente | GPU passthrough | /mnt/modelos (mp0 tank-lexar) | qwen4-base loaded (n_ctx 131072); GGUF históricos en /mnt/modelos/gguf | /v1/models OK | pendiente interna | unidad+config internas sin preservar | PENDIENTE interno |
| CT251 Hermes | guía §3.D + COMP03-B; GitHub §7 para repo | v1.0.5 e84079c39520; runtime python 3.14.9 gestionado; node 26.12.1 gestionado | gateway 9120 / dashboard 9119 (unidades preservadas); config.yaml con secretos NO versionado | 17 categorías skills, 6 plugins (NO en git) | ~/.hermes (sessions/memories/cron/vault) | proveedor custom:basalt-b15d → 164:8134 | compresión COMP03-B aceptada funcionalmente | unidades preservadas; config reinyectable | skills/plugins/config saneada sin exportar | PRESERVADO parcial |
| CT251 QMD | npm @tobilu/qmd@2.9.0 + runner K13H (repo) | 2.9.0 K22-A; node runtime v24.24.0 | unidad+Environment preservados; nft preservada | node v24.24.0 | índice activo k18-library-20261213-193035/index.sqlite | — | hashes store.js verificados | patch restaurable determinista | índices experimentales = HISTÓRICOS | VALIDADO |
| CT253 vision-lfm | guía §2 "recuperar receta real" | llama.cpp :8080 activo | interno pendiente | — | /opt/modelos/lfm | LFM2.5-VL-3B-Q4_K_M.gguf servido | /v1/models OK | pendiente | receta+unidad sin preservar | PENDIENTE interno |
| CT255 haystack | runbooks R05 (repo) + lock preservado | hayhooks 2.5.0, haystack-ai 3.5.0, opensearch-haystack 10.0.1, uv 0.13.15 | unidades hayhooks/hayhooks-mcp preservadas; requirements.lock 65 pins preservado | venv python 3.13.5 | pipelines v2/v2.1/search_knowledge en repo; skynet-tecnico(-v2) solo en CT255 | qwen4-base local (posproceso) | tests v2.1 en repo | rollback/ dir en CT255 | pipelines antiguos; lock 115pkg sin identificar | VALIDADO parcial |
| CT255 MinerU | SKY-KNOWLEDGE01-CLEAN-INSTALL-R05 (repo) | MinerU 4.4.6, python 3.12.16, DocVortex 0.8.9, mineru-vl-utils 2.1.0 | venv k24-converters | uv 0.13.15 | qmd-structure lock 12 líneas preservado (nuevo) | — | evidencia R05 en repo | n/a | lock 115pkg + launcher C04G + audit-volume.py NO preservados | PENDIENTE |
| CT255 OpenSearch | apt (paquete deb) | 3.10.1, cluster skynet-haystack | unidad de paquete (NO custom — corrección) | — | — | — | 127.0.0.1:9200 responde | paquete | definición/config interna del cluster | VALIDADO (versión) |
| CT256 TEI | guía §2 "verificar uso" | TEI 1.8.2 d7af1fc (docs) | interno pendiente | GPU | — | bge-m3 (SHA256 b5e0ce34...), ONNX f8425123.../1eebfb28... (docs) | 4 puertos sin respuesta externa | pendiente | unidad+config internas sin preservar | PENDIENTE interno |
| CT257 Open WebUI | guía §3.E | versión exacta pendiente (docs: 0.14.0 en CT252 antiguo) | interno pendiente (docker probable) | PostgreSQL interno | /opt/open-webui-data (mp1) | — | /health OK en :8080 | pendiente | receta/branding/multiusuario sin preservar | PENDIENTE interno |
| CT259 forage | guía §2 | pendiente | interno pendiente | GPU passthrough (MCP) | — | — | — | — | sin inspección | PENDIENTE |
| CT260 skynet-office | guía §3 (ofimática) | pendiente | interno pendiente | nesting | — | — | — | — | sin inspección | PENDIENTE |
| CT102 searxng | guía §2 | pendiente | interno pendiente | firewall=1 | — | — | — | — | sin inspección | PENDIENTE |
| Corpus HTML | mirror 20261216 | — | SHA256SUMS en git | — | 2.8M en git | — | 17/17 evidencia R05 (docs) | git | — | VALIDADO |
| Biblioteca PDF | NO procedure de backup | — | — | — | 44 PDF 170M SOLO en CT255 | — | — | SIN respaldo (job disabled + PBS 403) | HUECO CRÍTICO | BLOQUEADO (decisión usuario) |
| Modelos GGUF | almacén externo (tank-lexar, /opt/modelos) | nombres+rutas en config/docs | — | — | NO en git (binarios) | qwen4-base, LFM2.5-VL-3B, Qwen3.6-35B*, gpt-oss-20b* (*históricos) | — | — | checksums no registrados en repo | DEPENDENCIA EXTERNA |
| Skills/plugins Hermes | guía §2 "exportar skills y configuración saneada" | 17 categorías, 6 plugins | NO en git | — | — | — | — | — | exportación pendiente | PENDIENTE |
| Compresión Hermes | COMP03-B (repo, commit 4bde890/f2dc148) | threshold 81920, prune 65536, ratio 0.20, protect_last_n 8, max_attempts 5 | receta hermes config set en COMP03-B | aux main/qwen4-base | — | — | aceptada funcionalmente (2 compresiones, sin reset) | revertir a checkpoint previo | candidato 106496 NO aplicado | VALIDADO FUNCIONAL |
| Acceso GitHub | guía §7 (deploy key) | ed25519, alias github-skynet | ssh config documentada | — | — | — | fetch+push verificados | rotación documentada | — | VALIDADO |

## 4. Python del sistema vs runtime real de Hermes (objetivo 3)

CT251:
- Python sistema (Debian 13): 3.13.5 — NO es el runtime de Hermes.
- Runtime real Hermes: /root/.hermes/tools/python-3.14.9+20261021-linux-x64/bin/python3 (gestionado por Hermes). Cadena de wrappers verificada: unidad dashboard → /root/.local/bin/hermes (script sh de 66 bytes) → /root/.hermes/hermes-agent/.hermes/bin/hermes → exec python3.14.9 -I. Unidad gateway → mismo binario interno directamente.
- Node: sistema v26.12.1; gestionado por Hermes /root/.hermes/tools/node-26.12.1-linux-x64 (misma versión); QMD usa runtime propio node v24.24.0 en /opt/skynet-qmd-lab-v1/runtime/.
- Regla de reconstrucción: el instalador de Hermes aprovisiona su runtime gestionado; no usar el python/node del sistema para ejecutar Hermes ni QMD. Las dependencias Python de Hermes las gestiona su propio runtime (no el venv del sistema).

CT255:
- Python sistema: 3.13.5. venv haystack: 3.13.5 (requirements.lock 65 pins, preservado). venv MinerU (k24-converters): 3.12.16. uv 0.13.15 como gestor. Los tres entornos son separados y no deben mezclarse.

## 5. Configuraciones históricas que NO deben reproducirse (objetivo 4)

1. Entradas de config de Hermes apuntando a 192.168.0.164:8080 y 192.168.0.167:8081 (endpoints sin respuesta; modelos Qwen3.6-35B-A3B-UD-IQ3_S y Qwen3-4B-Instruct = históricos).
2. CT252 openwebui (detenido, versión antigua) — sustituido por CT257.
3. Índices QMD experimentales (k07, k09, k15e/f, k20a, k26, k26e) — solo el activo k18-library-20261213-193035.
4. Checkpoint de compresión CTX128 — sustituido por COMP03-B (umbral 81920).
5. Candidatos NO aplicados: CTX-COMP04 (threshold 106496), CTX-COMP05 (límite nativo de resumen), CTX-BUDGET01, reasoning budget 16K — no reproducir como aceptados.
6. Parche title_leveling.py SHA256 65321bd03859803b80583a013f298995ae31a694c0ca43a5db8a72ef19a5982b — NEVERO reinstallar (guía §4); original verificado 09ba367f6f8e1ae230e7c4c88ab739809845744d9e6b9b21b5adf95a7c351607.
7. requirements-pre-*.txt de CT255 (snapshots 20261207/20261208) — históricos.
8. Clon /opt/skynet-repo de CT255 (339 behind, untracked) — actualizar con pull fast-forward cuando se autorice; nunca force reset ni usarlo como fuente.
9. Cambio de nameserver pendiente en Proxmox (CT251 1.1.1.1→192.168.0.254) — registrado, no aplicado; tocar solo con autorización.
10. Job de backup DISABLED — no reactivar en silencio; decisión del usuario (§7).
11. unused0 tank-sata03 en config de CT255 — residuo, no reproducir.

## 6. Comandos de solo lectura para el operador desde Proxmox (objetivo 5)

Ejecutar como root en prxsky1. Todo es lectura; ninguno reinicia ni modifica nada. Salidas recomendadas a fichero para adjuntar al repo.

Bloque genérico por contenedor (sustituir <ID> por 102, 250, 253, 256, 257, 259, 260):

```
pct exec <ID> -- bash -c '
echo "== $(hostname) ==";
echo "-- unidades activas --"; systemctl list-units --type=service --state=running --no-legend | awk "{print \$1}";
echo "-- unidades enabled custom --"; systemctl list-unit-files --state=enabled --no-legend | grep -vE "systemd|getty|dbus|cron|ssh|journal|logind|network|polkit|avahi|apt|man-db|e2scrub|fstrim|pve|qemu-guest|console-getty";
echo "-- puertos --"; ss -tlnp;
echo "-- runtimes --"; for b in python3 node docker llama-server llama.cpp ollama tei-text-embeddings-inference hound; do command -v $b >/dev/null 2>&1 && { echo "[$b]"; $b --version 2>/dev/null || $b version 2>/dev/null; } | head -2; done;
echo "-- docker --"; docker ps --format "{{.Names}} {{.Image}} {{.Ports}}" 2>/dev/null;
'
```

Comandos específicos adicionales:

- CT250 (250): `pct exec 250 -- ls -lh /mnt/modelos/gguf/` y `pct exec 250 -- systemctl cat llama-cpp-server 2>/dev/null || pct exec 250 -- bash -c 'systemctl list-unit-files | grep -iE "llama|cpp|basalt"'`
- CT253 (253): `pct exec 253 -- ls -lh /opt/modelos/lfm/` y `pct exec 253 -- bash -c 'systemctl list-unit-files | grep -iE "llama|lfm|vision"'`
- CT256 (256): `pct exec 256 -- bash -c 'systemctl list-unit-files | grep -iE "tei|embed"; ss -tlnp | grep -E "638|808"'` (confirmar en qué interfaz/puerto escucha TEI)
- CT257 (257): `pct exec 257 -- docker ps` y `pct exec 257 -- bash -c 'docker inspect $(docker ps -q) --format "{{.Name}} {{.Config.Image}} {{range .Config.Env}}{{println .}}{{end}}" 2>/dev/null | grep -viE "key|token|secret|password" | head -30'` (excluye secretos deliberadamente)
- CT259 (259): `pct exec 259 -- bash -c 'systemctl list-unit-files | grep -iE "hound|donsetch|forage"; ls /opt 2>/dev/null'`
- CT260 (260): `pct exec 260 -- bash -c 'systemctl list-unit-files | grep -iE "terminal|office"; ls /opt 2>/dev/null'`
- CT102 (102): `pct exec 102 -- docker ps 2>/dev/null || pct exec 102 -- bash -c 'systemctl list-unit-files | grep -i searx'`
- PBS y backups (bloquea la verificación de restauración):
```
pvesm status
pvesm list PBS-BCK2TB
pvesh get /cluster/backup --output-format json
```
- Estado vivo de huéspedes (complemento MCP ya disponible): `pct list`, `qm list`.

## 7. Disponibilidad y preservación (objetivo 6)

- Biblioteca 44 PDFs (170M, CT255 /opt/haystack/library): SIN respaldo verificable. Job de backup disabled (re-verificado), PBS-BCK2TB inspeccionable solo por operador (403 MCP). HUECO CRÍTICO — decisión del usuario: reactivar job, restaurar acceso PBS o exportar a almacén externo. No ejecutar sin autorización.
- Modelos GGUF: qwen4-base (CT250 :8134, loaded) y LFM2.5-VL-3B (CT253 :8080) disponibles en vivo; los GGUF históricos (Qwen3.6-35B-A3B-UD-IQ3_S, gpt-oss-20b-MXFP4) referenciados en config pero endpoint muerto. Ningún modelo ni checksum está registrado en git → registrar rutas+tamaño+SHA256 cuando el operador ejecute §6 (los ficheros son grandes; git solo debería guardar manifiestos con hashes).
- Corpus HTML Oracle: preservado en git con SHA256SUMS-mirror-20261216.txt. OK.
- QMD índice activo k18: ruta documentada; el índice binario no está en git (regenerable desde corpus admitido + procedimientos QMD; no sobrescribir el operativo durante pruebas).
- Skills/plugins Hermes: 17 categorías + 6 plugins solo en CT251 (~/.hermes/). Guía §2 exige exportación saneada — PENDIENTE.
- Configuración Hermes: estructura no sensible documentada (puertos, proveedor activo, modelos STT/TTS); config.yaml completo contiene secretos y permanece fuera de git por diseño.
- Lock 115 paquetes MinerU (guía §4): NO localizado en CT255 (búsqueda uv.lock/requirements* profundidad ≤5). El lock preservado (65 pins) es del venv haystack; el nuevo requirements-qmd-structure.lock (12 líneas) es del entorno qmd-structure. Pendiente: localizar el lock de 115 o corregir la guía.
- Launcher C04G y audit-volume.py: solo documentación en repo (SKY-KNOWLEDGE01-C04G-*); scripts NO preservados. Pendiente recuperar desde CT255.
- CT255: swap al 99.9% (observación de salud); nvidia-smi no disponible en PATH del contenedor (verificar internamente).

## 8. Pendientes y bloqueos

BLOQUEADO (requiere operador/decisión usuario):
1. Biblioteca 44 PDFs sin respaldo (§7.1).
2. PBS-BCK2TB no inspeccionable vía MCP (403) → verificar copias y restauración con §6.
3. Inspección interna de CT250/253/256/257/259/260/102 → comandos §6.

PENDIENTE (documental/técnico, sin bloqueo):
4. Exportar skills/plugins de Hermes saneados + plantilla de configuración sin secretos.
5. Localizar lock 115 paquetes MinerU; preservar launcher C04G y audit-volume.py.
6. Decidir preservación vs descarte de pipelines skynet-tecnico/-v2 (CT255).
7. ~~Añadir VM254/VM100 a la tabla §2 de la guía maestra~~ COMPLETADO:VM100, VM205, VM254 y VM258 añadidos a la tabla §2 de la guía maestra en este hito (evidencia: auditoría 31fac3e §2, sin repetir inventario Proxmox).
8. Registrar manifiesto de modelos (rutas+tamaños+SHA256) cuando exista acceso a CT250/253.
9. Actualizar clon de CT255 (339 behind) con autorización.

Conclusión: los artefactos preservados son coherentes y libres de secretos, pero la reconstrucción integral desde GitHub sigue requiriendo los pendientes 1-9. La revisión corrige los puntos señalados y acota el alcance real de la auditoría original.

## 9. Verificación de segunda pasada (mismo día, ejecución adicional)

Comprobaciones reales ejecutadas sin repetir inventario Proxmox:

1. Repo sincronizado: `git fetch origin` + `git merge --ff-only origin/main` → ya actualizado en b0c2526; main == origin/main (push publicado).
2. Artefactos presentes y legibles: infra/systemd/ (4 unidades), infra/nft/qmd-mcp.nft, infra/python/{requirements-haystack.lock (65 pins), requirements-qmd-structure.lock (11 paquetes)}, research/artifacts/qmd-k22a/{README.md, store-js.patch (127 líneas)}.
3. Scan de secretos sobre los diffs completos de 31fac3e, 6c7cdcd y b0c2526 (claves privadas, ghp_/github_pat_/sk-/AKIA, password/token con valor): sin coincidencias.
4. Hito documental completado en este commit: filas VM100/VM205/VM254/VM258 añadidas a la tabla §2 de la guía maestra (cierra pendiente 7) y correcciones tipográficas en este informe.
5. Sin cambios en: compresión (umbral 81920 aceptado; 106496 sigue candidato en evaluación, no aplicado, /compact no ejecutado), servicios, redes, claves SSH, memoria ni configuración de Hermes.
