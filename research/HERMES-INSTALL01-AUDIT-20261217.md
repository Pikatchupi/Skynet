# HERMES-INSTALL01 — Auditoría de instalación limpia de Skynet

Fecha: 2026-12-17 (UTC). Auditora: Hermes (CT251). Modo: solo lectura sobre infraestructura; escritura limitada a este repositorio.
Objetivo: verificar que Skynet puede reconstruirse desde cero usando GitHub (Pikatchupi/Skynet) como fuente de verdad.

## 1. Alcance y método

- Inventario vivo vía MCP Proxmox (solo lectura): cluster, 16 huéspedes, configs, interfaces, backups.
- Inspección local CT251: versiones, unidades systemd, puertos, QMD, skills/plugins.
- Inspección SSH CT255 (clave skynet-ingestion, solo lectura): stack Haystack/MinerU.
- Sondas HTTP GET de lectura a CT250/253/256/257/QMD.
- Contrast con el repo (450 ficheros trackeados, .git 3.5M, sin LFS).
- No se ejecutó ninguna reconstrucción, instalación, reinicio ni cambio de configuración.

## 2. Inventario vivo verificado (prxsky1, PVE 9.2.26, kernel 7.0.14-28-pve)

Nodo: AMD Ryzen 9 7900 (12C/24T), 188 GiB RAM (62% uso), uptime 14d. Stores: tank-sata01/02/03, tank-fikwot-vms/rag, local, local-lvm, PBS-BCK2TB (estado "unknown").

| ID | Nombre | Tipo | Estado | IP | Rol verificado |
|----|--------|------|--------|----|----------------|
| 100 | ovol8vm01 | VM l26 | stopped | ISO Oracle R8 | lab, onboot=false |
| 102 | searxng | CT | running | .168 | SearXNG, firewall=1 |
| 103 | w11ov1 | VM Win11 | running | DHCP (.111) | lab Win11, OVMF+TPM, pool SKYNET-LAB |
| 205 | SKYNECITO | VM Win11 | running | DHCP | NO documentada en guía maestra |
| 250 | llama-cpp | CT | running | .164 | llama.cpp :8134 (qwen4-base cargado, n_ctx 131072); GPU passthrough; mp0 /tank-lexar/modelos→/mnt/modelos; :8080 sin respuesta (entrada de config obsoleta) |
| 251 | hermes-agent | CT | running | .165 | Hermes v1.0.5; gateway :9120, dashboard :9119; QMD MCP :8181; chromium CDP :9222 |
| 252 | openwebui | CT | stopped | .172 | versión antigua, onboot=false |
| 253 | vision-lfm | CT | running | .167 | llama.cpp :8080 con LFM2.5-VL-3B-Q4_K_M.gguf (visión auxiliar); :8081 sin respuesta |
| 254 | ragflow | VM l26 | stopped | — | conservada, onboot=false |
| 255 | haystack | CT | running | .170 | ver §4 |
| 256 | tei | CT | running | .171 | TEI 1.8.2 d7af1fc; GPU TEI detenido (histórico); CPU :6381 sin respuesta externa — pendiente verificación interna |
| 257 | openwebui-clean | CT | running | .166 | Open WebUI activo en :8080 (NO :8090 como dice la guía) |
| 258 | codex-agent | VM l26 | running | — | NO documentada en guía maestra |
| 259 | forage | CT | running | .173 | Hound/Donsetch según guía; interno pendiente (sin SSH) |
| 260 | skynet-office | CT | running | .174 | Open Terminal según guía; interno pendiente (sin SSH) |
| 900 | hermes-test | CT | stopped | DHCP | pool SKYNET-LAB, onboot=false |

Backups: 1 job (backup-c61c1a43-6f8a) DISABLED, cubre solo 250/251/252 → 13/16 huéspedes sin respaldo. PBS-BCK2TB estado "unknown".

## 3. CT251 (hermes-agent) — verificado en vivo

- Debian 13 trixie, Python 3.13.5, Node v26.12.1 (sistema) + runtime QMD v24.24.0, systemd 257.13, Hermes Agent v1.0.5 (2026.9.24, e84079c39520). `uv` NO instalado.
- Unidades (sin secretos, preservadas en infra/systemd/):
  - hermes-gateway.service (mtime 2026-12-10): `hermes gateway run` → WS :9120 (config.yaml gateway.port=9120).
  - hermes-dashboard.service (mtime 2026-11-15): `hermes dashboard --host 0.0.0.0 --port 9119 --no-open`.
  - skynet-qmd-mcp.service (mtime 2026-12-15): node v24.24.0 → `.qmd-skynet-k22a/dist/cli/qmd.js mcp --http --host 192.168.0.165 --port 8181`, INDEX_PATH=/opt/skynet-qmd-lab-v1/k18-library-20261213-193035/index.sqlite, pre-start nft /etc/skynet/qmd-mcp.nft.
  - donsetch-chromium.service: usuario donsetch-browser, CDP :9222 (ya preservada en research/donsetch/).
- Corrección guía maestra: el dashboard escucha en 9119 y el gateway WS en 9120 (la guía dice lo contrario).
- QMD: `@tobilu/qmd` 2.9.0 disponible en npm (latest). Build activo K22-A = npm 2.9.0 + parche dist/store.js (47 líneas, función normalizePassagePhrase).
  - store.js original SHA256 fe52319fad22f35114facd1808253908dfcc69faf8343bc33e3ab7449aa2b824 (coincide con EXPECTED_SHA del runner benchmark/qmd-k13h-quoted-passages-20261213.py, ya en el repo).
  - store.js parcheado SHA256 3601654db4fb43b107b2989d384813cf5c84603fe29a4d6cf93836fb36e270d2 (coincide con OW03-QMD-MINERU-CONSOLIDATION-20261215.md).
  - Verificación en vivo: hashes del fichero instalado coinciden → el estado actual es exactamente el K22-A documentado. Reconstrucción determinista: npm i @tobilu/qmd@2.9.0 + patch del runner K13H. Patch generado también como artefacto (research/artifacts/qmd-k22a/).
- Hermes config: proveedor activo custom:basalt-b15d → http://192.168.0.164:8134/v1, modelo qwen4-base, ctx 131072. STT faster-whisper (base), TTS piper. config.yaml contiene secretos → NO se versiona; la reconstrucción requiere reinyección manual de credenciales (auth.json/credentials/ fuera de git).
- Skills: 17 categorías en ~/.hermes/skills/. Plugins: donsetch, google, hermes-mobile-app-connector, hermes-verifier, qqbot, weixin.
- Índice QMD activo: k18-library-20261213-193035/index.sqlite. /opt/skynet-qmd-lab-v1 contiene además índices experimentales (k07, k09, k15e/f, k20a, k26, k26e) — histórico, no reconstruir.
- Puertos: 22, 25 (postfix), 9119, 9120, 8181 (QMD, /health ok, uptime ~1.9d), 9222 (CDP solo localhost).
- Pendiente de nameserver registrado en Proxmox (1.1.1.1→192.168.0.254), no aplicado.

## 4. CT255 (haystack) — verificado por SSH

- Debian 13 trixie, kernel 7.0.14-28-pve, uptime 10d. uv 0.13.15, Python 3.13.5 (sistema y venv), MinerU 4.4.6 con Python 3.12.16 en experiments/qmd-structure/k24-converters/mineru.
- Stack Python (venv /opt/haystack/venv): hayhooks 2.5.0, haystack-ai 3.5.0, opensearch-haystack 10.0.1, openai 3.65.0, fastapi 0.165.2, uvicorn 0.55.0. requirements.lock (65 pins) preservado en infra/python/.
- OpenSearch 3.10.1 (deb), nodo "haystack-01", cluster "skynet-haystack" en 127.0.0.1:9200. Unidad opensearch.service: systemctl la muestra activa pero /etc/systemd/system/opensearch.service no existe como fichero propio → probablemente unidad del paquete; preservar definición de paquete en reconstrucción (pendiente menor).
- Unidades custom preservadas en infra/systemd/:
  - hayhooks.service: `hayhooks run --host 192.168.0.170 --port 1416 --pipelines-dir /opt/haystack/pipelines --workers 1`.
  - hayhooks-mcp.service: `hayhooks mcp run --host 192.168.0.170 --port 1417 --pipelines-dir /opt/haystack/pipelines-mcp` (IDÉNTICA a la ya preservada en rag/agent/skynet-agent-v1/).
- Pipelines vivos: pipelines/{skynet-agent-v2, skynet-tecnico, skynet-tecnico-v2, skynet-tecnico-v2.1}, pipelines-mcp/search_knowledge. En repo: rag/agent/skynet-agent-v1|v1.1|v2 (search_knowledge en v1), rag/haystack/hayhooks/skynet-tecnico-v2.1 (+tests). skynet-tecnico y skynet-tecnico-v2 (versiones anteriores) solo viven en CT255 → preservar o descartar explícitamente (decisión del usuario; hoy son histórico sustituido por v2.1).
- Library: 44 PDFs, 170M en /opt/haystack/library. NO hay PDFs en git (0 trackeados, sin LFS). Con el job de backup DISABLED y PBS "unknown", la biblioteca carece de respaldo verificable → HUECO CRÍTICO DE DATOS.
- html-corpus: mirror Oracle docs 20261216 preservado en git con SHA256SUMS-mirror-20261216.txt (2.8M) → OK.
- Clon /opt/skynet-repo en CT255: 9f2efba, 339 commits detrás de main, con untracked (benchmark __pycache__, probes/gemma-haystack-live-v1.py). El clon vivo NO es la fuente de verdad; CT251 /opt/skynet-repo sí (main = origin/main). Actualizar o marcar obsoleto.
- Swap CT255 al 99.9% (2Gi/2Gi según MCP) → observación de salud, no bloqueante.
- nvidia-smi no disponible en PATH del contenedor (dispositivos GPU passthrough según config MCP) → pendiente verificación interna.

## 5. Otros huéspedes (sondas de lectura)

- CT250 :8134 /v1/models → qwen4-base loaded (basalt, n_ctx 131072). :8080 sin respuesta. Interno (unidades llama.cpp) pendiente: sin clave SSH.
- CT253 :8080 → LFM2.5-VL-3B-Q4_K_M.gguf servido. :8081 sin respuesta. Interno pendiente.
- CT256 :6380/:6381/:8080/:8081 sin respuesta externa. TEI 1.8.2 documentada (d7af1fc, modelos bge-m3 pesos SHA256 b5e0ce34... y ONNX f8425123.../1eebfb28...). Interno pendiente: sin clave SSH.
- CT257 :8080 /health → {"status":true}, HTTP 200. Open WebUI activo (versión exacta pendiente de verificación interna; guía dice 0.14.0 para CT252 antiguo). :8090 sin respuesta → corregir guía.
- CT259/CT260/CT102: sin clave SSH ni sondas documentadas → interno pendiente.

## 6. Matriz de trazabilidad (componente → fuente de verdad → estado)

| Componente | Fuente en GitHub | Estado |
|---|---|---|
| Docs/estado (CURRENT_STATE, research/, ROADMAP) | repo | VALIDADO (132 ficheros research) |
| Corpus HTML Oracle | repo html-corpus/ + SHA256SUMS | VALIDADO |
| Procedimiento QMD K22-A | repo benchmark/qmd-k13h-*.py + docs OW03/K26 | VALIDADO (hashes verificados en vivo) |
| QMD package base | npm @tobilu/qmd@2.9.0 | VALIDADO (disponible en registry) |
| Patch QMD store.js | research/artifacts/qmd-k22a/store-js.patch (nuevo) + regenerable | PRESERVADO (doble vía) |
| Unidades CT251 (gateway, dashboard, qmd-mcp) | infra/systemd/ (nuevo) | PRESERVADO |
| Regla nft QMD | infra/nft/qmd-mcp.nft (nuevo) | PRESERVADO |
| Unidades CT255 (hayhooks, hayhooks-mcp) | infra/systemd/ (nuevo) + rag/agent/skynet-agent-v1/ | PRESERVADO |
| requirements haystack | infra/python/requirements.lock (nuevo) | PRESERVADO |
| Pipelines v2/v2.1/search_knowledge | repo rag/ | VALIDADO |
| Pipelines skynet-tecnico(-v2) antiguos | solo CT255 | PENDIENTE (decisión usuario) |
| Biblioteca 44 PDFs (170M) | NO en git, backup DISABLED | HUECO CRÍTICO |
| Modelos GGUF (CT250 /mnt/modelos, CT253 /opt/modelos) | NO en git (binarios grandes) | DEPENDENCIA EXTERNA documentar rutas/nombres |
| Credenciales Hermes/Proxmox/GitHub | fuera de git (por diseño) | REINYECTAR manualmente |
| Unidades CT250/253/256/257/259/260/102 | solo en cada huésped | PENDIENTE (sin SSH) |
| Definición OpenSearch (paquete) | paquete deb | PENDIENTE menor |
| VM205, VM258 | no en guía maestra | DOCUMENTAR en guía |

## 7. Correcciones a la guía maestra aplicadas en este commit

1. Open WebUI CT257 escucha en :8080 (no :8090).
2. Gateway Hermes WS :9120, dashboard :9119 (invertido respecto a la guía).
3. Añadir VM205 SKYNECITO y VM258 codex-agent al inventario.
4. QMD: build activo K22-A reproducible desde npm+runner K13H; hashes verificados 2026-12-17.
5. Backups: job DISABLED, 13/16 sin respaldo; PBS-BCK2TB "unknown".

## 8. Pendientes / bloqueos documentados

- BLOQUEADO (sin acceso): inspección interna de CT250, CT253, CT256, CT257, CT259, CT260, CT102 (no hay clave SSH en CT251 para ellos). No repetir pruebas ya superadas; pendiente cuando el usuario proporcione acceso o autorize otro mecanismo.
- HUECO CRÍTICO: biblioteca 44 PDFs sin respaldo verificable (backup job disabled + PBS unknown). Requiere decisión del usuario (reactivar backup, PBS, o export externo). NO ejecutar sin autorización.
- CT256 TEI CPU y CT250 Gemma no responden externamente en puertos documentados → verificar internamente.
- Clon CT255 desactualizado (339 behind) + untracked → actualizar con pull --ff-only cuando el usuario lo autorice (norma operativa: nunca force reset).
- nameserver CT251 pendiente de aplicar en Proxmox (1.1.1.1→192.168.0.254): registrado, no tocado.

## 9. Conclusión

Skynet es reconstruible desde GitHub para: docs, corpus HTML, procedimientos QMD (determinista, hashes verificados), pipelines activos, unidades y reglas de CT251/CT255 (preservadas en este commit). NO es reconstruible hoy para: biblioteca PDF (sin respaldo), modelos GGUF (dependencia externa, rutas documentadas), credenciales (reinyección manual), ni internos de CT250/253/256/257/259/260/102 (sin acceso SSH). Los bloqueos están documentados en §8; ninguno impide continuar la auditoría.
