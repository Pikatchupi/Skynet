# Skynet — guía maestra de instalación limpia
Fecha: 2026-12-17. Prioridad obligatoria. Estado: BORRADOR DE CONTROL Y RECONSTRUCCIÓN; instalación limpia integral aún no ejecutada.
Responsables intercambiables: operador humano o Hermes. GitHub será la fuente de verdad de instrucciones; modelos, corpus, secretos y backups se recuperan desde sus almacenes autorizados.

## Actualización 2026-12-19 — SKY-MEDIA-PILOT02
[Receta y evidencia de generación CUDA](SKY-MEDIA-PILOT02-20261219.md) (5f025ad). Prevalece sobre las referencias históricas a CUDA False. CT261 generación 1024x1024 BF16, 8 pasos, 52.67 s primera carga; Basalt restaurado /health OK. Instalar dispositivos NVIDIA y bibliotecas de usuario del driver compatible según receta, sin DKMS/toolkit innecesario. Validación de imagen, pico de VRAM, permisos temp, exclusión mutua y retorno fiable a inferencia pendientes antes de promoción. No bloquear clean install por media ni dejar ambos motores activos sin validación.

## Actualización 2026-12-18 — checkpoint vigente (leer primero)
[Checkpoint operativo y relevo](SKYNET-CHECKPOINT-20261218.md), commit d17795c6328f714694c716cce2b0844f9394e51a; [evidencia Hermes móvil/voz](SKY-HERMES-NOTIFY01-20261218.md). Estas decisiones prevalecen sobre pins e instrucciones históricas incompatibles.
- Pin Hermes de referencia **stable 1.0.7 SHA 364f6582025d4c9c85690e1030924699f175b02d**, no 1.0.5. PM nativo, conservar snapshot pre-hermes-106; exportar configuración, skills y perfiles saneados. Gateway 9120 Webapp y dashboard 9119 conservado; NPM LAN-ONLY Oviedo/Gijón, HTTPS/auth/WebSocket, app Android y notificaciones funcionales. Verificación pendiente de VPN/Gijón, proxy efectivo, acceso directo, denegación y rutina push. No migrar dashboard por inercia.
- STT local Small/es validado en Live; notas de voz Android pendientes upstream. Perfil de navegador persistente privado, no migrar cookies ni eludir caducidad; skill laboral solo propias/grupos y solo lectura, exportar mediante custodia autorizada, nunca al repo. Aprobaciones smart; no confiar seguridad a skill/LLM.
- Pirólisis ACL histórica completada; conservar capacidad de construcción hasta decidir ejecutor. Protección final obligatoria: separar lab/research de INFRA-PROD y dependencias propias de Hermes; revisar token no separado, datastore admin y pool admin, permisos efectivos positivos/negativos, no asumir que pools bastan. No retirar ACL/generar privilegios automáticamente.
- ComfyUI CT261 piloto laboratorio sin CUDA disponible en captura; preservar manifiesto/lock, no promover ni asignar GPU sin validación y autorización. Media y TTS no bloquean núcleo.
- Radar semanal interno Jarvis (Hermes alternativa) pendiente de implementación; desactivar avisos dispersos solo tras inventario nativo, mantener seguridad, propuestas de research con aprobación concreta y sin actualización automática. SKY-TTS01: evaluar voces existentes locales antes de entrenar; no es requisito previo de instalación limpia.
- Sigue pendiente copia restaurable independiente y artefactos, inventario consumidores, QMD aislado, reconstrucción paralela y promoción humana. No confundir operativo actual con limpio certificado.

## 1. Objetivo y reglas
Reconstruir Skynet desde contenedores nuevos, sin copiar entornos experimentales completos ni depender del historial de chat. Inventariar primero la infraestructura real y comparar con GitHub. No reinstalar ni detener producción durante la auditoría. Prueba en entorno aislado y autorización explícita antes de cambios de servicio o uso exclusivo de GPU. No introducir motores, parches ni herramientas nuevas para ocultar defectos. Cada receta debe tener comandos exactos, versiones/commits, configuración sin secretos, dependencias, rutas, checksums, pruebas, logs y rollback. Marcar lo reconstruido pero no probado como tal. No actualizar automáticamente a latest.

## 2. Inventario de partida (contrastar en vivo)
| Nodo/CT | Componente | Evidencia y pendiente |
|---|---|---|
| prxsky1 / 102 | SearXNG | NATIVO (no Docker): searxng.service + gunicorn, venv /usr/local/searxng/venv (Py 3.13.5), bind .168:8080; versión SearXNG, settings.yml y /opt/openserp pendientes (INSTALL01-C §5.1) |
| prxsky1 / 250 | Basalt, Qwen4, DFlash2 | ADA02: activo skynet-inference-ada02.service (0.8.0-ada.1 precompilado, NVFP4 nativo, INT8/128K/8 slots/DFlash2); original skynet-inference.service preservado como rollback. Arranque automático nuevo habilitado (I1); reboot real pendiente. Ver receta ADA02 §3.B. |
| prxsky1 / 251 | Hermes, QMD MCP | checkpoint CTX128; exportar skills y configuración saneada, QMD índice y versiones |
| prxsky1 / 253 | Vision Bridge | vision-lfm.service; llama.cpp 1.0.0-dev commit 7e960f4, CPU (-ngl 0), :8080; LFM2.5-VL-3B Q4_K_M 1.6G + mmproj Q8_0 557M (SHA256 pendientes) |
| prxsky1 / 255 | Haystack, MinerU, corpus | runbooks R05; preservar lock y scripts exactos |
| prxsky1 / 256 | TEI | build desde fuente (no deb): router 1.8.2, git d7af1fc + Cargo.lock, binario ORT, Debian 12; tei-cpu :6381; reranker bge = servicio TRANSITORIO; ExecStart de tei-cpu por recuperar (INSTALL01-C §3, §5.4) |
| prxsky1 / 257 | Open WebUI | NATIVO (no Docker): open-webui.service, venv uv Py 3.12.16, open-webui 0.14.0, :8080; datos /opt/open-webui-data; branding y env saneado pendientes |
| prxsky1 / 259 | Forage + DonSeTch MCP | forage.service (:3672, git ead0b21) + donsetch-mcp.service (Rust 5.7.13, :8765); NO hay servicio hound independiente (hound-lab = lab); qmd-dev/validation = entorno dev QMD (INSTALL01-C §4, §5.6) |
| prxsky1 / 260 | Open Terminal | open-terminal.service 0.19.2, venv, :8000, LibreOffice 26.8.3.1, usuario root; service.env y /opt/skynet-office pendientes |
| prxovi1 / 107,110 | NPM y phpIPAM | dependencia externa; HTTPS y GET autenticado verificados; escritura no probada |
| prxsky1 / 100 | ovol8vm01 | VM QEMU stopped (ISO Oracle R8), lab, onboot=false |
| prxsky1 / 205 | SKYNECITO | VM QEMU Win11 running, 16 GiB/954 GiB, pool INFRA-PROD, onboot no activo (auditoría 31fac3e) |
| prxsky1 / 254 | ragflow | VM QEMU stopped, conservada, onboot=false |
| prxsky1 / 258 | codex-agent | VM QEMU Linux running, 8 GiB/64 GiB, onboot=false |
No asumir que todos los CT históricos son necesarios. CT252 y otros recursos: clasificar tras auditoría. Hardware de referencia Ryzen 9 7900, 192 GB RAM, RTX4060Ti 16GB, ZFS NVMe; verificar antes de dimensionar.

## 3. Orden propuesto (validar grafo de dependencias en auditoría)
A. Proxmox, almacenamiento, red, DNS interno, firewall, GPU passthrough/driver y PBS. PBS-BCK2TB observado inaccesible y tarea de backup deshabilitada; verificar copias y restauración antes de intervención destructiva.
B. Inferencia Basalt CT250: **ADA02 aceptado para clean install** (selección cerrada, estabilidad prolongada y reconstrucción LXC pendientes). [Receta vigente, hashes, configuración, evidencia y rollback](SKY-BASALT-ADA02-CLEAN-INSTALL-20261217.md) (4acba91). Basalt-Ada v0.8.0-ada.1 precompilado + jesdga Qwen4-35B-A3B-NVFP4 revisión e986e975935d96b01f491dd9f9bf4ca9dce112d5, DFlash2, INT8, 131072, 8 slots, spec8; 161.6 t/s individual, 371.61 agregado, E2 12/12, F1 13/13, G1 4/4, Hermes y Open WebUI funcionales. DMTP incompatible. No reproducir build antiguo salvo rollback. Verificar perfil experto, digest release, arranque real tras reboot, seguridad, estabilidad y compresión automática real; no activar ajustes experimentales. [CTX128](SKY-HERMES-CTX128-INSTALL-CHECKPOINT-20261216.md) histórico.
C. Servicios de conocimiento, búsqueda y herramientas: QMD, Haystack, TEI, Hound, Vision Bridge, Open Terminal. Determinar cuáles son operativos/experimentales, dependencias reales y modelos; restaurar datos e índices por mecanismos nativos. No sobrescribir índice QMD operativo durante pruebas.
D. Hermes: versión, proveedor, MCP, permisos, skills, memoria autorizada, credenciales nuevas; verificar herramienta real y aislamiento. CTX-COMP03-B (80 Ki) es baseline funcional histórico; CTX-COMP04: cap configurado 106496, umbral efectivo observado 98304, contexto 131072, poda 65536, auxiliar main/qwen4-base, reasoning_effort none, extra_body.enable_thinking false, timeout 120. Compactación automática CLI 48.671 s, committed, sin fallback, rearme prompt 44644; warning reply_anchor documentado. Aceptación funcional CLI, gateway/dashboard y reconstrucción limpia pendientes. No forzar 104 Ki ni aplicar candidatos de límite adicional. Receta vigente [configuración de contexto](SKY-CONTEXT-CLEAN-INSTALL-20261217.md) (57b9c6e); checkpoint histórico [CTX-COMP03-B](SKY-HERMES-CTX-COMP03-B-20261217.md).
E. Open WebUI: perfiles, conexiones, autenticación, branding, multiusuario. Validar desde cliente. SKY-UI-CTX01: compactación nativa 0.14.0 habilitada vía API persistente, umbral/cap 98304, retención 40%, compresor qwen4-base, SYSTEM_MODEL_PARAMS reasoning_effort none y custom_params.enable_thinking false (global para tareas auxiliares). Manual 3.448 s, resumen persistido y contabilizado, continuidad QMD y thinking normal conservados; automática pendiente de uso real. Receta, backup/rollback y provisioning de token administrativo local en [configuración de contexto](SKY-CONTEXT-CLEAN-INSTALL-20261217.md) (57b9c6e). Sin parches nuevos; no repetir campaña artificial.
F. Integraciones externas: GitHub, Proxmox, phpIPAM y otras aprobadas. Crear credenciales fuera de GitHub. phpIPAM: URL https://ipadm.pika.com.es/api/herminio/; token en archivo protegido de Hermes. No publicar secretos. Verificar DNS real sin --resolve, saneamiento de cabeceras proxy y permisos API efectivos; GET 200 verificado con --resolve. No dar por verificada escritura. Auditar permisos antes de reproducir acceso.

## 4. Ingestión documental: fase 2 aceptada funcionalmente, no instalación limpia probada
Fuentes vigentes (corrección R05 commit 71ac0b4):
- [Instalación limpia MinerU](SKY-KNOWLEDGE01-CLEAN-INSTALL-R05-20261216.md)
- [Procedimiento maestro de ingestión](SKY-KNOWLEDGE01-INGESTION-PROCEDURE-R05-20261216.md)
- [STATE R05](SKY-KNOWLEDGE01-HERMES-R05-STATE-20261216.md)
- [Propuesta de skill](SKY-KNOWLEDGE01-SKILL-UPDATE-PROPOSAL-R05-20261216.md)
Entorno uv 0.13.15, Python 3.12.16, MinerU 4.4.6, DocVortex 0.8.9, mineru-vl-utils 2.1.0; lock 115 paquetes en CT255. Recuperar íntegros lock, launcher C04G, audit-volume.py, configuración y llamadas nativas C05; no basta con citar rutas de un CT que se destruirá. Guardar scripts y manifest en GitHub o almacén de artefactos referenciado con hashes. Usar uv nativo y verificar importaciones; no copiar site-packages ni cache contaminada.
Comando de conversión: mineru-kit parse <PDF> --tier advanced --ocr-mode txt --pages all --format zip --output outputs/<doc>.zip. Configuración y entorno según runbook. Posproceso nativo cells y luego titles sobre mismo objeto, roundtrip skip_defaults=True; qwen4-base local. Nunca reinstalar parche title_leveling.py SHA256 65321bd03859803b80583a013f298995ae31a694c0ca43a5db8a72ef19a5982b; original verificado 09ba367f6f8e1ae230e7c4c88ab739809845744d9e6b9b21b5adf95a7c351607.
Corpus experimental: 8 PDF/6552 páginas admitidos por MinerU; 2 fuentes (519 páginas PDF de origen) recuperadas vía HTML oficial, espejo 95 archivos. No confundir admisión con indexación. Conservar originales, artefactos, manifiestos y evidencia 17/17; citación HTML URL+anclaje, no páginas inventadas. Skill skynet-ingestion: aprobación 84fba9ee y versionado definitivo pendientes de confirmación al redactar esta guía. Conservar skill completa y recursos y documentar mecanismo de restauración.
Prueba obligatoria: entregar PDF desconocido a Hermes sin receta adicional y verificar recepción, conversión, auditoría, posproceso, admisión/cuarentena, evidencia y repetición idempotente. Coordinar GPU; no detener inferencia sin autorización. Fase 3: validación QMD aislada con corpus admitido y citas trazables, benchmark frente al índice previo; no iniciada.

## 5. Encargo HERMES-INSTALL01 (siguiente)
Auditoría de solo lectura de GitHub frente a infraestructura real, incluida phpIPAM como contraste (no fuente infalible). Para cada componente producir ficha de instalación desde cero, comandos y versiones exactos, dependencias, configuración exportable saneada, inventario de datos/modelos con rutas y checksums, restauración de skills, credenciales por nombre y cómo provisionarlas (nunca su valor), health/smoke y rollback. Clasificar validado, candidato, histórico, pendiente o bloqueado. Recuperar artefactos faltantes sin exponer claves. Guardar guías y matriz de trazabilidad en GitHub, actualizar esta guía con enlaces verificados y commit. No reinstalar, modificar servicios, redes, QMD ni inventario durante esta auditoría. No repetir benchmarks cerrados. No declarar receta probada si solo se reconstruyó.
Después de aprobación, ejecutar instalación de referencia aislada por etapas, registrar desviaciones y actualizar recetas. Operador humano y Hermes deben poder seguir las mismas instrucciones.

## 6. Puertas de aceptación global
- [ ] Inventario y dependencias contrastados; todas las recetas exactas versionadas.
- [ ] Datos, modelos, lockfiles, scripts, skills y artefactos recuperables; hashes verificados.
- [ ] Backup y restauración comprobados; plan rollback y autorización de ventana.
- [ ] Despliegue aislado desde cero, sin reutilizar venv/caches experimentales.
- [ ] Inferencia y contexto largo; compresión sostenida o limitación aceptada explícitamente.
- [ ] Hermes, herramientas, UI, visión, búsqueda y ofimática funcionales según alcance definitivo.
- [ ] Ingestión autónoma de documento nuevo con gates y procedencia.
- [ ] QMD aislado: recuperación, referencias y regresiones aceptadas antes de promoción.
- [ ] Seguridad, DNS, permisos, persistencia y multiusuario comprobados.
- [ ] Evidencia de ejecución, versiones y commit final; aprobación humana antes de reemplazar producción.

Esta guía es el índice y contrato de reconstrucción, no una receta integral ya ejecutable: las secciones sin comandos verificados son entregables obligatorios de HERMES-INSTALL01.

## 7. Mecanismo de acceso a GitHub desde CT251 (documentado en SKY-IPAM01, 2026-12-17)

Desde diciembre de 2026 Hermes (CT251) tiene acceso directo y permanente al repo `Pikatchupi/Skynet`. No se necesitan `gh`, tokens HTTPS ni saltos por CT255.

Provisioning (repetible en una reconstrucción limpia):

1. Generar clave dedicada sin passphrase: `ssh-keygen -t ed25519 -f ~/.ssh/skynet-github_ed25519 -N "" -C "hermes-ct251-deploy"`.
2. Autorizar en GitHub: repo → Settings → Deploy keys → Add deploy key; pegar la clave pública y marcar "Allow write access". La clave pública NO es secreta; la privada nunca se copia al repo ni a logs.
3. Configurar el alias SSH en `~/.ssh/config`:
   ```
   Host github-skynet
     Hostname github.com
     User git
     IdentityFile ~/.ssh/skynet-github_ed25519
     IdentitiesOnly yes
   ```
4. Repo local: `git clone git@github-skynet:Pikatchupi/Skynet.git /opt/skynet-repo` (o `git remote add origin git@github-skynet:Pikatchupi/Skynet.git` si ya existe).
5. Verificación: `ssh -T git@github-skynet` debe responder "Hi Pikatchupi/Skynet!"; validar pushes con `git push --dry-run` antes del primero real.

Reglas: la clave privada solo vive en `~/.ssh/` del contenedor; rotación = generar nueva, reemplazar la deploy key en GitHub y eliminar la anterior. Permisos efectivos de la deploy key (lectura/escritura) auditados en SKY-IPAM01 con fetch + push --dry-run; la escritura real se ejercita en el primer commit de esa auditoría.

## 8. Integración MikroTik Oviedo — procedimiento reproducible (SKY-NET01, 2026-12-17)

Documenta el acceso REST al router de Oviedo (MikroTik hAP ax^2, RouterOS 7.25.1, 192.168.0.254). Inventario y conciliación: `research/SKY-NET01-MIKROTIK-OVIEDO-20261217.md`. Skill de operación: `skills/mikrotik-management/SKILL.md`.

### 8.1 Provisioning en el router (lado operador, sin secretos en el repo)

1. Certificado TLS del router: el servicio `www-ssl` (puerto 445) usa el certificado `oviedo-https` y publica la API en `https://192.168.0.254:445/rest/`. En una reconstrucción limpia: generar/importar certificado (propio o CA interna), asociarlo a `www-ssl` y exporting la CA/fuerza del certificado a un fichero accesible desde CT251.
2. Servicio: `www-ssl` habilitado en 445; verificar que la REST API no esté desactivada para el protocolo (si una llamada devuelve 403 HTML, revisar `rest-plain`/`rest-secure` en el webserver).
3. Usuario dedicado:
   - Grupo con políticas `read,write,api,rest-api` (o usuario en grupo existente con esas políticas).
   - Usuario `herminio` con ese grupo y `address=192.168.0.165/32` (solo IP de CT251; fuera de esa IP la conexión se corta).
   - Nota: el permiso `write` de RouterOS NO está limitado técnicamente a DNS; la restricción a DNS es operativa (skill + aprobación humana), no técnica.
4. Secretos en CT251 (fuera del repo, chmod 600, nunca logueados ni transcritos):
   - CA: `/root/.hermes/secrets/skynet-ca.crt`.
   - Credencial: `/root/.hermes/secrets/mikrotik-oviedo.netrc` (máquina 192.168.0.254, login herminio).

### 8.2 Verificación de acceso (CT251)

```
curl -s --max-time 30 -o /dev/null -w '%{http_code}\n' \
  --cacert /root/.hermes/secrets/skynet-ca.crt \
  --netrc-file /root/.hermes/secrets/mikrotik-oviedo.netrc \
  https://192.168.0.254:445/rest/ip/dns/static
```

Esperado: `200` y 20 registros (dic-2026). TLS siempre con `--cacert`; prohibido `-k`/`--insecure`. Comprobar código HTTP y cuerpo en cada llamada.

### 8.3 Mapeo API REST ↔ consola (resumen operativo)

`GET`=print (200) · `PUT`=add (201 + `Location`) · `PATCH`=set (200) · `DELETE`=remove (204) · `POST`=comando de consola. Errores con `error`/`message`/`detail` en el cuerpo. Detalle: manual.mikrotik.com/docs/developer-guides/rest-api.

### 8.4 Prueba de escritura reversible (patrón aprobado para DNS)

Patrón obligatorio (skill mikrotik-management): 1) PRE-CHECK GET del inventario DNS completo y comprobar que el nombre temporal NO existe; 2) PUT con TTL 60s, nombre inequívoco y comment "prueba reversible - eliminar" → esperar 201 y extraer `.id` de `Location`; 3) DELETE exclusivamente por esa ID, capturando el código HTTP; 4) POST-CHECK: comparar el inventario final COMPLETO con el original (todos los campos), no solo el contador. Nunca modificar registros existentes sin autorización explícita.

Primera ejecución (2026-12-17, con aprobación): PUT 201 → GET 21 → DELETE (código no capturado por typo en `-w`; no se declara 204 verificado) → GET 20 con el temporal ausente. Rollback verificado por estado final; los 20 registros originales resultaron idénticos campo a campo. Detalle: informe SKY-NET01 §6.1 y skill.

### 8.5 Restricciones operativas (skill mikrotik-management)

- Alcance fase actual: solo Oviedo (Gijón posterior).
- Escrituras: solo DNS estático, solo con aprobación humana previa y prueba reversible; resto de menús (firewall, NAT, VPN, DHCP, interfaces, rutas, usuarios, scripts, certificados) = solo lectura o fuera de alcance.
- Prohibido: consultar menús con posibles credenciales (`user`, `script`, `certificate`), leer/mostrar/versionar secretos, desactivar validación TLS, instalar herramientas adicionales o desarrollar MCP propio.
- Evidencia: respuestas API originales a fichero (no transcribir); manifiesto con códigos HTTP; persistir tras cada hito.

---

## Correcciones verificadas en vivo — HERMES-INSTALL01 (2026-12-17)

Fuente: research/HERMES-INSTALL01-AUDIT-20261217.md (auditoría read-only, commit 31fac3e).

1. CT251 Hermes: gateway WS escucha en 9120 (config.yaml gateway.port=9120) y dashboard en 9119 (unidad hermes-dashboard.service --port 9119). Los valores "dashboard 9120 / gateway 9119" de secciones anteriores están invertidos respecto al estado vivo verificado.
2. CT257 openwebui-clean: Open WebUI responde en :8080 (/health {"status":true}); el puerto :8090 no responde.
3. CT250 llama-cpp: el endpoint activo es :8134 (qwen4-base loaded, n_ctx 131072). :8080 no responde; las entradas de config de Hermes que lo referencian (Qwen3.6-35B, gpt-oss-20b) son históricas.
4. CT253 vision-lfm: :8080 activo (LFM2.5-VL-3B-Q4_K_M.gguf); :8081 no responde.
5. CT256 tei: TEI 1.8.2 (d7af1fc); la sonda externa del 2026-12-17 a :6380/:6381/:8080/:8081 no obtuvo respuesta, pero la inspección interna INSTALL01-C muestra text-embeddings escuchando en 0.0.0.0:6381 (tei-cpu) y 192.168.0.171:6382 (reranker transitorio) → el socket está abierto; posible hang del proceso o límite de la sonda. Re-sondear desde dentro del CT antes de declarar caído.
6. Inventario: añadir VM205 SKYNECITO (Win11, 16 GiB, 954 GiB, pool INFRA-PROD, no onboot) y VM258 codex-agent (Linux, 8 GiB, 64 GiB, onboot=false), ausentes de esta guía.
7. QMD: build activo K22-A = npm @tobilu/qmd@2.9.0 + parche dist/store.js; hashes SHA256 verificados en vivo y coincidentes con OW03 y con EXPECTED_SHA del runner benchmark/qmd-k13h-quoted-passages-20261213.py. Patch preservado en research/artifacts/qmd-k22a/.
8. Backups: único job (backup-c61c1a43-6f8a) DISABLED cubriendo 250/251/252; 13/16 huéspedes sin respaldo; PBS-BCK2TB estado "unknown". Biblioteca 44 PDFs de CT255 (170M) sin respaldo verificable → pendiente de decisión del usuario.
9. Artefactos preservados en este repo (commit 31fac3e): infra/systemd/{hermes-gateway,hermes-dashboard,skynet-qmd-mcp,hayhooks}.service, infra/nft/qmd-mcp.nft, infra/python/requirements-haystack.lock, research/artifacts/qmd-k22a/.

---

## Correcciones verificadas — HERMES-INSTALL01-C (2026-12-17, evidencia interna del operador)

Fuente: research/HERMES-INSTALL01C-EVIDENCE-20261217.md (5 salidas del operador en research/artifacts/install01c-evidence/).

1. Docker: ningún LXC inspeccionado tiene docker en PATH (7 CT con sección vacía + confirmación del operador: los 9 LXC activos de prxsky1 tampoco). Todo nativo systemd. Alcance acotado: VMs 100/205/254/258 y prxovi1 sin evidence sobre Docker.
2. CT257 Open WebUI: nativo, NO Docker. open-webui.service + venv uv Python 3.12.16, open-webui 0.14.0, :8080, datos /opt/open-webui-data.
3. CT102 SearXNG: nativo, NO Docker. searxng.service + gunicorn del venv /usr/local/searxng/venv, bind .168:8080. Versión SearXNG pendiente (git con ownership "dubious").
4. CT256 TEI: build desde fuente (git d7af1fc + Cargo.lock), binario ORT /opt/tei/ort/bin/text-embeddings-router 1.8.2, Debian 12. El reranker bge-2048-lab es un servicio TRANSITORIO (systemd API, no persiste tras reinicio): recuperar su comando de arranque antes de reiniciar el CT.
5. CT259: no hay servicio "Hound" independiente. Operativos: forage.service (:3672, git ead0b21) y donsetch-mcp.service (binario Rust DonSeTch 5.7.13, git a4bad42, :8765). hound-lab y qmd-dev/runtime/validation = entornos lab/dev.
6. CT250 Basalt: el binario operativo es /opt/basalt-ada/bin/basalt. CORRECCIÓN INSTALL01-D (operador): es un servidor HTTP Python (sistema 3.13.5) que lanza un motor de inferencia ELF nativo como proceso hijo; repo git 4dfb546; binarios compilados bin-multi/ (78M en disco, contiene basalt de 137M) y bin/ (153M) fuera de git; drop-in 90-lab-concurrency.conf eleva --max-running de 1 a 8. RECUPERADO (INSTALL01-D): config operativa b15d-operational.json (729 B), build-basalt.sh (repo github.com/KurrynDev13/Basalt-Ada, CUDA 13.5, arch 89), CMakeCaches, perfil qwen4exp-40x256.prof y logs de build → research/artifacts/install01d-basalt/.
7. CT253: llama.cpp 1.0.0-dev commit 7e960f4, inferencia SOLO CPU (-ngl 0), modelos LFM2.5-VL-3B Q4_K_M (1.6G) + mmproj Q8_0 (557M).
8. Inventarios pip de 4 venvs preservados en infra/python/inventory-*.txt (33/268/78/49 paquetes): snapshots puntuales, NO lockfiles reproducibles.
9. CTX-COMP04: cap 106496 aplicado, disparador efectivo observado 98304; aceptación funcional CLI y limitaciones en SKY-CONTEXT-CLEAN-INSTALL-20261217.md. No modificar más parámetros sin necesidad real.
10. ARQUITECTURA OBJETIVO (INSTALL01-D): el objetivo NO es reconstruir todos los contenedores, sino desplegar 7 LXC nuevos agrupados por función (skynet-inference, skynet-agent, skynet-knowledge, skynet-search, skynet-chat, skynet-vision, skynet-office), migrar solo componentes seleccionados y retirar experimentos/restos previa verificación de dependencias (Haystack, Hayhooks, OpenSearch, TEI, RAGFlow, SearXNG, Forage y variantes experimentales EXCLUIDOS de la reconstrucción). Matriz actual→objetivo, receta de Basalt recuperada y revisión K31/OW01–OW06 en research/HERMES-INSTALL01D-TARGET-ARCH-20261217.md.

## Actualización ADA02 — selección del motor (2026-12-17)
La receta ADA02 de §3.B prevalece sobre la descripción histórica del motor en INSTALL01-C/D. Se mantiene el nuevo motor activo por decisión del operador. ADA02-I1 posterior: operador verificó original inactive/disabled y nuevo active/enabled, health ok, sin reinicio. Conservar original y modelos para rollback; arranque real tras reboot pendiente. Las pruebas de compresión anteriores corresponden al motor/modelo anterior: configuraciones conservadas, validación automática con NVFP4 pendiente de uso real. No repetir benchmark cerrado ni perseguir DMTP o KV alternativos sin una necesidad medida.

## REASON01 — control de razonamiento Hermes (2026-12-17)
Campaña cerrada, sin cambio definitivo de parámetros. [Informe y receta](SKY-HERMES-REASON01-20261217.md) (ad74c8f). Mantener `providers.basalt-b15d.extra_body.reasoning_budget_tokens: 16384`, `agent.reasoning_effort: low` (clave documentada, envío efectivo no verificado), compresión `reasoning_effort: none`, `extra_body.enable_thinking: false`. Candidato 4096 descartado como optimización: 78 s con 16K frente a 80 s con 4K, una ejecución real por configuración. El operador verificó restauración de 16384. Sin cambios globales Basalt/UI. Priorizar conocimiento persistente de herramientas, no más tuning sintético. Validación automática de compresión con NVFP4 y arranque real siguen pendientes.

## OWUI-AWARENESS01 — prompt de sistema Skynet (2026-12-17)
Estado: revisión preparada y versionada; aplicación y prueba funcional pendientes. Prompt íntegro: [skynet-system-prompt.md](artifacts/owui-awareness01/skynet-system-prompt.md), commit de98d8e (lectura posterior idéntica al contenido escrito). Se preserva literalmente el prompt facilitado por el operador, añadiendo exclusivamente un bloque de identificación de QMD, DonSeTch/Hound, Vision Bridge y Open Terminal dentro de Autonomía y herramientas. No sustituir las reglas existentes de QMD (searches tipadas, no mezclar query/searches, rerank=false, léxica primero para identificadores, get hasta 100 líneas), fuentes, privacidad, aislamiento, autorización, persistencia y entrega.
Instalación: restaurar el prompt mediante la configuración nativa de Open WebUI en el ámbito efectivo que corresponda; comprobar primero su ubicación (modelo, configuración global o preferencias de usuario). El operador ha mostrado el prompt efectivo, pero no se ha verificado su almacenamiento ni aplicado el nuevo texto. No inferir ausencia de prompt de params={}. En CT257 GET /api/v1/models devuelve JSON con data; GET /api/v1/models/ devuelve HTML, no utilizar esa ruta para inventario. Modelo objetivo skynet, base qwen4-base, toolIds server:mcp:qmd, server:mcp:donsetch, vision_bridge_tool; filterIds vision_bridge; terminal=true y machineId configurado (no reutilizar UUID sin verificar en instalación nueva); web_search=false, memory=false. Conservar capacidades, filtros y permisos. Los demás modelos ocultos quedan fuera de esta revisión. No tocar Basalt, compresión, código ni servicios. Validar en conversación nueva una consulta técnica sin indicar herramientas, comprobando selección autónoma, referencias, ausencia de operaciones no autorizadas y mantenimiento del comportamiento anterior. No declarar validado hasta realizar prueba. El prompt no es barrera de seguridad.

## HERMES-AWARENESS01 — memoria e identidad (2026-12-17)
Aceptado para reconocimiento y selección autónoma de herramientas, no certificación general de calidad técnica. Archivos de instalación: [MEMORY.md](artifacts/hermes-awareness01/MEMORY.md) (da0b0d3) y [SOUL.md](artifacts/hermes-awareness01/SOUL.md) (d403310). Reconstruidos del texto aplicado y verificado por operador, lectura GitHub idéntica a escritura; no exportación binaria del CT. Comparar hashes con archivos reales antes de migrar; MEMORY reconstruida 1583 caracteres JS frente a wc -m 1592 reportado por operador, discrepancia pendiente de aclarar. Adaptar direcciones, CT, rutas y capacidades a topología final; no copiar credenciales. Ubicaciones HERMES_HOME/SOUL.md y HERMES_HOME/memories/MEMORY.md; conservar USER.md existente. Backup CT251 /root/.hermes/backups/awareness01-20261217-095932. Límites 2200/1375 sin cambios; USER.md intacto (416 caracteres), MEMORY reportada 1592. Sesión nueva o /new para cargar cambios. No modificar código ni permisos.
C1 mismo prompt RMAN que REASON01: 65 s frente a 78 s con 16K original, 0 skills, 5 scripts, 8 tools CLI, contexto 41.3K; reconoce QMD desde memoria, evita skill de ingestión y no inspecciona servicios. Una ejecución, no garantía estadística. C2 prompt abierto sin nombrar herramientas: 127 s, 2 skills, 1 file, 8 scripts, 5 tools CLI, contexto 43.2K. Selecciona QMD autónomamente, reconoce DonSeTch pero no lo ejecuta al considerar suficiente la evidencia local. No operaciones BBDD visibles. Respuesta Flashback Drop correcta en enfoque general pero omite RECOVER TABLE como alternativa principal tras PURGE, propone TSPITR sin advertir impacto sobre otros objetos del tablespace recuperado, omite row movement para Flashback Table TO SCN/TIMESTAMP. No aprobar receta SQL ni afirmar contraste web. C2 alcance distinto, no comparar latencias directamente. Mantener memoria/SOUL y 16K; evitar prompt tuning por caso particular. Pendiente calidad retrieval/selección de cobertura en tareas reales. OWUI-AWARENESS01: operador confirma prompt guardado; ubicación exacta de almacenamiento y prueba funcional siguen sin verificar.
JARVIS futuro: [SKY-JARVIS-AUTH01](SKY-JARVIS-AUTH01-20261217.md), d7daf73; autorización verbal pendiente, enforcement externo al LLM y permisos mínimos, no implementación actual.

## EFFICIENCY01 — contrato vigente de reinstalación Hermes y búsqueda (2026-12-17)
**Limpieza funcional cerrada; reconstrucción limpia no ejecutada.** [Receta, configuración, exclusiones, evidencia, rollback y checklist](SKY-HERMES-EFFICIENCY01-20261217.md), commit b17219351b6a2c7322d6aa7e6355daf74ac658e1, contenido verificado tras escritura. Esta sección y su receta prevalecen sobre instrucciones anteriores incompatibles.
- Reinstalar Hermes 1.0.5 stable e84079c39520, Basalt ADA02, QMD MCP directo, skill qmd-retrieval archivada, SOUL/MEMORY/USER autorizados (MEMORY entrada QMD actualizada para cargar skill antes de query), DonSeTch plugin nativo 5.7.13 a4bad421 y binario local con BladeBro 4.9.1/Chromium CDP loopback. Mantener razonamiento 16384/low y compactación vigente.
- Configurar web.backend=donsetch, search_backend/extract_backend vacíos, replace_builtin_web=false, auto_install/auto_update=false. Deshabilitar grounded-citations y web-searxng. No reinstalar hermes-verifier ni auxiliary.skynet_verifier; no crear skynet-knowledge/Haystack MCP. Proveedor GPT-OSS histórico excluir tras revisar otros consumidores. No deshabilitar todos los plugins bundled indiscriminadamente.
- D6 dirigido: web_search 1.28s, web_extract 0.74s, total CLI 9.9s, 3 API, respuesta correcta PostgreSQL17 pg_dump --schema-only. QMD C7 carga skill autónomamente, 127s frente a ~388s B6, pero omite RMAN RECOVER TABLE; calidad técnica NO certificada. No reabrir benchmark Oracle como requisito de limpieza.
- Plugin DonSeTch solo local stdio supervisado en versión inspeccionada; CT251 ya aloja DonSeTch + BladeBro + Chromium. CT259 mantiene HTTP para OWUI. Candidato: una instalación binaria junto a Hermes, dos procesos stdio/HTTP nativos, navegador/caché compartidos solo si concurrencia y permisos lo permiten. No adaptador propio. La agrupación anterior de siete LXC es propuesta, no obligación. No eliminar CT259 ni cambiar OWUI ahora.
- EXCLUIR SearXNG, Haystack, Hayhooks, OpenSearch, Forage, RAGFlow, verifier y variantes experimentales de instalación nueva; TEI condicionado a validación QMD nativo. Auditar dependencias antes de retirar servicios vivos. No copiar configuraciones antiguas indiscriminadamente.
- BLOQUEANTES de retirada: exportación saneada real de config/skills/memorias y hashes, recuperación pin exacto y artefactos DonSeTch/CDP, validación QMD corpus aislado y embeddings/reranker nativos, inventario consumidores, backup/restauración PBS. Conservar históricos para rollback. Ningún CT eliminado.
Siguiente: HERMES-INSTALL01-E, auditoría de consumidores y recuperación de artefactos faltantes. No más tuning sintético ni cambios de prompts por una pregunta particular.

## Open WebUI — principios Skynet y modos de asistencia (clean install, 18/12)
Decisión del operador: incorporar en la clean install de Open WebUI las seis reglas comunes de [SKYNET-PRINCIPIOS.md](../SKYNET-PRINCIPIOS.md) (609eca0); conservar el prompt funcional, evitar duplicaciones, verificar configuración efectiva y aplicar diff por vía nativa. Evaluar y configurar, si la versión lo permite, dos presets/modelos personalizados nativos `Skynet — Resolución` (directo, crítico y eficiente) y `Skynet — Aprendizaje` (didáctico y acompañamiento profesional), mismo backend qwen4-base, mismas fuentes y rigor, sin modelos adicionales ni código propio. Documentación oficial https://docs.openwebui.com/features/models/ y https://docs.openwebui.com/features/models/system-prompts-and-parameters/ ; comprobar en versión instalada precedencia y configuración real de prompts, herramientas y permisos. Validar ambos contra misma incidencia y controles en chats nuevos; registrar diferencias y exportar perfiles reproducibles. Hermes SOUL se revisará en su ámbito, sin cambios ahora. No desplegado en instalación actual; conservar rollback.

## HERMES-PROFILE01 — exportación nativa de perfiles (18/12/2026)

**Exportación e integridad aceptadas; importación no ejecutada.** Evidencia de consola del operador en prxsky1/CT251. Hermes stable 1.0.7 local 364f6582025d, instalación git, Python 3.14.9; perfiles default (qwen4-base) y research existentes, gateways running. Gateway/dashboard habilitados. No cambiar servicios ni perfiles activos.

- CLI instalada confirma `hermes profile export [-o OUTPUT] profile_name` y `hermes profile import [--name NAME] archive`. Exportación real de ambos perfiles y copia al host mediante `pct pull`; archivos chmod 600. Usar shell login `pct exec 251 -- bash -lc ...` para resolver el PATH de Hermes (primer intento con bash -c falló antes de exportar). No instalar nada adicional.
- Ubicación de las copias tanto en prxsky1 como en CT251: `/root/skynet-backups/hermes-profiles-20261218-191729/`; el host contiene también SHA256SUMS. Conservación privada exclusivamente, nunca subir archivos ni secretos a GitHub.
- default.tar.gz 1.5 MiB según ls -lh (aprox.), 690 entradas, 62 SKILL.md, config.yaml, SOUL.md, memories/MEMORY.md, memories/USER.md y manifest del conector móvil presentes. SHA256 `9fddcaf702babd96ff5c0ac53b1681ab198696a6fe5d16c7ae1966b1788c5051`.
- research.tar.gz 14 MiB según ls -lh (aprox.), 267 entradas, 1 SKILL.md, config.yaml, SOUL.md y manifest del conector móvil presentes; MEMORY.md y USER.md no aparecen en la lista filtrada. SHA256 `b006717a950d30574908568980441890018ac690752e99acf04f8f39196a98ef`.
- Ambos `tar -tzf` y `sha256sum -c SHA256SUMS` correctos. La copia del host está fuera del CT, pero no fuera del servidor físico. No afirmar que incluye credenciales, recursos externos, historial completo, índice QMD o dependencias instaladas; revisar alcance en la restauración aislada. No importar en default activo ni reactivar gateway/rutinas/mensajería duplicadas. Revisar y provisionar secretos por vía autorizada.
- Receta nativa de recuperación candidata: instalar Hermes pin vigente, verificar `hermes profile import --help`, importar archivo en perfil de prueba aislado con nombre nuevo, revisar rutas y permisos, comprobar skills y configuración efectiva, validar funcionamiento antes de promover. El perfil research actual no sustituye aislamiento futuro de Skynet-Research. No se ha probado importación.
- CLI nativa ofrece también `hermes backup [-o OUTPUT] [-q] [-l LABEL] [-k N] [--routines-paused]`, `hermes import`; quick solo estado crítico y no sustituye exportación de skills. Backup ZIP histórico 52 MB (10/12) observado; no se ha generado otro ZIP en esta etapa.
- PBS: tarea backup-c61c1a43-6f8a (250,251,252, snapshot, PBS-BCK2TB) deshabilitada; destino inaccesible en la comprobación (No route to host). Identificación interna del equipo y mecanismo de encendido por Hermes, arranque aún no confirmado. No reactivar tarea ni declarar backup ejecutado. Cuando esté disponible, backup manual según tarea habitual y registrar resultado real.

Pendientes de consolidación: artefactos externos/pins DonSeTch, BladeBro y QMD si no se han recuperado; PBS independiente/restauración aislada. No repetir exportación ni benchmarks sin motivo.

## SKY-NET01 — IoT/Tasmota y conocimiento operativo en phpIPAM (18/12/2026)

- Decisión de diseño del operador: estudiar una red aislada para los dispositivos Tasmota/IoT, probablemente VLAN/SSID IoT con segmentación y reglas explícitas. Pendiente de diseño e inventario, no aprobado aún un cambio de direccionamiento, firewall, VLAN o migración. Conservar funcionamiento de domótica y acceso autorizado de los agentes/servicios necesarios, validar DNS, conectividad y mecanismos de recuperación antes de migrar; no abrir acceso general desde IoT hacia infraestructura.
- Caso real PBS Oviedo: Tasmota Basic 192.168.0.142 controla el botón POWER de prxbckov (PBS 192.168.0.242) como **pulsador momentáneo**, confirmado por operador. `POWER OFF` es reposo normal, no demuestra apagado del servidor. Se observó retorno a OFF aproximadamente 1,5 s tras ON y disponibilidad intermitente del puerto 8007 durante intentos repetidos; no atribuir definitivamente causa ni estado del host solo al relé. Verificar identidad y estado real del servidor (puerto 8007 y datastore), evitar pulsaciones repetidas o a ciegas; si se confirma apagado y hay autorización, una pulsación y esperar arranque, sin reintentos automáticos. Consultar procedimiento existente pbs-nightly.sh.
- Fuente de conocimiento operativa: complementar las descripciones existentes de ambas IP en phpIPAM con función del relé, relación servidor-relé, semántica OFF y necesidad de verificar estado antes de pulsar. Encargo a Hermes: localizar los registros exactos, conservar descripciones anteriores, emplear API nativa con permisos existentes, verificar lectura tras cambio, informar antes/después sin credenciales. Si escritura denegada, detenerse e informar; no elevar permisos. Actualización todavía no verificada en esta fecha. Revisar la memoria propuesta por Hermes para corregir la interpretación previa de enchufe continuo; no usar memoria como sustituto del inventario.

### Cierre de escritura phpIPAM — evidencia del agente, 18/12/2026
- PATCH nativo `addresses/{id}/` en phpIPAM 1.8.1 con la identidad existente: HTTP/API 200 success para ids 41 y 42, GET posterior coincide exactamente. id 41: `Tasmota pulsador POWER PBS; OFF=reposo, no estado del PC`. id 42: `Poxmox Backup server Ovi; POWER 192.168.0.142; verificar antes`. Preservada descripción anterior de id 42. Solo description como campo objetivo; no afirmar comparación de todos los metadatos. Escritura y lectura confirmadas, no se cambió esquema.
- description tiene límite observado 64 caracteres ASCII (64 aceptado, 65 rechazado). Primer payload largo falló SQLSTATE 22001/1406. El agente hizo sondeos de escritura innecesarios, dejó valor temporal y verificó restauración a null antes del cambio autorizado. No repetirlos. En futuras tareas verificar documentación/esquema y adaptar longitud antes de escribir; no usar registros reales como pruebas de límites.
- PBS físico llegó a estar accesible por HTTPS 8007, título de servicio prxbckov1 observado; datastore PBS-BCK2TB en MCP seguía unknown y listing falló 400 Bad Request vía 500 PVE. No atribuir a montaje ni afirmar disponibilidad de backups. Se detuvieron pulsaciones repetidas cuando se aclaró semántica del relé. No backup manual confirmado ni programación reactivada.
- Propuesta de memoria corregida staged (requiere aprobación en Hermes: `/memory pending`); no se afirmó guardada. Revisar/rechazar propuesta anterior errónea si sigue pendiente. La tarea de escritura terminó tras instrucción explícita de detener investigación.

### Encendido remoto de servidores físicos — ampliación de diseño (18/12/2026)
Decisión del operador: extender progresivamente el mecanismo de encendido remoto con Sonoff/Tasmota configurado como pulsador a todos los servidores físicos grandes de ambas sedes; los mini-PC quedan opcionales según necesidad. El PBS es la referencia funcional conocida, no prueba de que el resto ya disponga de este hardware. No comprar, instalar, cablear ni modificar dispositivos en este checkpoint.
- Inventariar en phpIPAM la relación unívoca servidor/dispositivo, sede, función (pulsador POWER frente a interruptor de alimentación), estado de reposo y procedimiento autorizado. Integrarlos en la propuesta de red IoT aislada y permitir acceso únicamente a componentes autorizados.
- Antes de implantar otros dispositivos, comprobar compatibilidad de hardware y seguridad eléctrica; no asumir que un Sonoff Basic estándar ofrece contacto seco apto para la placa base. Usar mecanismo adecuado y verificado.
- Jarvis (Oviedo) y futuro coordinador de Gijón podrán supervisar el estado y solicitar/ejecutar encendido autorizado según política y automatizaciones existentes. Verificar identidad y estado real del host antes de una única pulsación, esperar y comprobar servicios; prohibir bucles de pulsación o usar OFF del relé como prueba de apagado. Ante estado ambiguo o ausencia de arranque, detenerse y notificar. No realizar apagado mediante pulsación a ciegas.

## PBS manual — recuperación del datastore y backup (18/12/2026, 19:53 CET)
- Desde prxsky1, error preciso: datastore BCK2TB en offline maintenance mode. SSH a prxbckov1 confirmó `/mnt/datastore/BCK2TB` montado en /dev/sdb1 ext4 (1.8T, 482G ocupados, 1.3T disponibles) y mantenimiento offline. Procedimiento nativo `proxmox-backup-manager datastore update BCK2TB --delete maintenance-mode` en PBS; posteriormente backup operativo. Referencia oficial https://pbs.proxmox.com/docs/proxmox-backup-manager/synopsis.html . No tocar configuración de storage PVE ni ACL.
- Tarea manual `skynet-pbs-manual-20261218` vía systemd-run/vzdump, IDs 250,251,252, storage PBS-BCK2TB, snapshot solicitado, notes-template {{guestname}}, notification-system. Log final 19:53:03: Backup job finished successfully, UPID OK, servicio deactivated successfully, notificación mail-to-root. CT251 running, snapshot con freeze/thaw y limpieza: 24.061 GiB lógicos, 6.333 GiB nuevos, 4.276 GiB comprimidos, 73.7% reutilizado, 2m27s. CT252 detenido de origen (modo stop), rootfs y mp1 /opt/open-webui-data incluidos, 20.01 GiB lógicos, 205.294 MiB nuevos, 99% reutilizado, 1m50s. Fragmento no incluye métricas CT250; job de selección global exitoso. No se ha probado restauración ni verificación de contenido.
- Tarea programada PVE anterior deshabilitada; no se modificó mediante procedimiento manual. CT251 tenía manifest previo 18/12 01:02:08, por lo que no inferir ausencia de otros backups por deshabilitación de esta tarea. CT252 manifest previo 06/12. Revisar cobertura final: CT257 openwebui-clean no incluido en este job histórico; no asumir protección de todos los CT operativos. PBS se dejó accesible al lanzar copia; estado posterior del modo mantenimiento/energía no verificado.

### Piloto backup autónomo Herminio CT257 — bloqueado por ACL (18/12/2026)
- Herminio consultó la guía, confirmó CT257 running y rootfs más mp1 (/opt/open-webui-data, backup=1), PBS-BCK2TB disponible con 1.32 TiB libres; no tareas visibles en ejecución. Seleccionó herramienta MCP nativa proxmox_backup_guests, snapshot, solo CT257, sin pruning. Dos solicitudes de arranque en turnos distintos fallaron HTTP 403 POST /nodes/prxsky1/vzdump por falta de Datastore.AllocateSpace en /storage/PBS-BCK2TB. Tercer turno no repitió el POST; GET de definición devuelve 403 Datastore.Allocate. Este último permiso no es necesariamente requisito de backup y listar storage permitió observar disponibilidad.
- No se inició ni verificó copia CT257. Protocolo de parada respetado en tercer turno; no cambios de ACL, tareas, Tasmota ni almacenamiento. No ampliar permisos por inercia: verificar identidad/token, permisos efectivos sobre storage y VM.Backup en CT257, decidir alcance mínimo y autorización humana; no conceder administración general del datastore. Para clean install diseñar identidad de backup limitada y prueba positiva/negativa. No repetir sin cambio efectivo de permisos; operación manual alternativa si se decide no delegar todavía.

### Decisión de permisos de backup persistentes — 18/12/2026
Operador confirma que la capacidad de backup delegado debe conservarse en la clean install, no concederse y retirarse para cada copia. En prxsky1 se aplicó y verificó: rol HermesBackupTest (`VM.Backup`) asignado a hermes-adm@pve en /vms/257, y rol nativo PVEDatastoreUser (`Datastore.AllocateSpace,Datastore.Audit`) en /storage/PBS-BCK2TB. Token api con privsep=0 hereda ambos; salida de permisos efectivos confirma los privilegios. No se concedió Datastore.Allocate ni PVEVMAdmin sobre CT257. Mantener estas ACL actuales hasta revisión definitiva por decisión del operador; no caducan automáticamente.
En reconstrucción limpia reproducir **la capacidad funcional** de ejecutar y consultar backups autorizados, no copiar ACL literalmente ni asumir que los IDs serán iguales. Elegir identidad/token de backup con separación de privilegios y alcance por recurso o pool autorizado, adaptar nombres, destinos y roles a la topología definitiva, revisar el alcance real de VM.Backup y Datastore.AllocateSpace (no son una autorización por operación; aplicar restricciones externas si se requiere solo crear copias). Verificar prueba positiva sobre el recurso autorizado y negativa fuera de ese ámbito. No ampliar permisos a otros CT ni a administración de datastores por esta decisión. Piloto de ejecución CT257 todavía pendiente de resultado tras el cambio. 

### SKY-HERMES-BUDGET01 — Presupuesto de ejecución por turno — 20/12/2026
- Cambio autorizado: `agent.run_budget_seconds: 600 -> 1800` aplicado con `hermes config set agent.run_budget_seconds 1800`.
- Backup previo: `~/.hermes/config.yaml.bak-BUDGET01-20261220` (sha256 `e68bfe2e…5b2`, idéntico al original). Verificación: `hermes config get agent.run_budget_seconds` = 1800; diff = única línea 1462.
- Motivo: SKY-AUTH01c quedó interrumpido por el aviso wrap-up al 80 % del presupuesto wall-clock por turno (log: `budget=600s, elapsed=487s`). 1800 s permite tareas administrativas/instalación y pruebas con intervalos en un turno.
- Sin cambios: `max_turns: 50`, guardrails de bucle (warn 2/3/2, hard-stop 3/5/3), compresión (threshold 0.50, target_ratio 0.20), timeouts implícitos del proveedor, contexto del motor (131072) y `reasoning_budget_tokens` (16384).
- Clean install: reproducir `agent.run_budget_seconds: 1800` en config.yaml (o CLI nativa equivalente).
- Rollback: `cp ~/.hermes/config.yaml.bak-BUDGET01-20261220 ~/.hermes/config.yaml` o `hermes config set agent.run_budget_seconds 600`.
- Referencia piloto: SKY-AUTH01c (Chromium persistente systemd + `browser.cdp_url`) — informe en `SKY-AUTH01c-INFORME.md` (raíz del repo).

### SKY-AUTH02 — Consulta consolidada de incidencias: candidata v2.2.1 (lab) — 20/12/2026

**Candidata instalada como skill independiente**: `incidencias-pendientes-lab`, alias `/incislab`. La estable `incidencias-pendientes` (v2.2.0) queda INTACTA y sigue siendo la usada por selección automática. La candidata solo se ejecuta bajo petición expresa. Condiciones autorizadas: solo lectura, mismo ámbito, sin modificar Chromium/Hermes/Basalt, sin dependencias adicionales, sin promoción todavía.

**Comportamiento de Chromium persistente (observado en esta tarea)**:
- El daemon de navegador y la sesión persisten entre llamadas `browser_exec`: una sesión ServiceNow iniciada sigue válida en llamadas posteriores sin re-login (verificado en dos días de pruebas).
- Las pestañas creadas persisten entre llamadas; el script de la candidata reutiliza la pestaña real (`ensure_real_tab`+`goto_url`) y no acumula pestañas en uso normal.
- Navegar a `/login.do` con sesión viva NO re-renderiza el formulario de login: la rama de autenticación de la candidata no puede validarse de forma no destructiva. **Prueba de autenticación PENDIENTE hasta que la sesión caduque naturalmente** (no cerrar la sesión a propósito para probarla).
- Timeout de herramienta: el flujo completo cabe holgadamente en el presupuesto por defecto de `browser_exec`; suites multi-modalidad usar timeout ~500 s.

**Nuevo presupuesto de ejecución medido (20/12/2026)**:
- Estable v2.2.0 (3 llamadas navegador): 4,1 s en-llamada en modalidad de una página; wall-clock con carga de skill y turnos intermedios: 19,2 s (línea base SKY-AUTH02).
- Candidata v2.2.1 (1 llamada navegador): ~6-7 s por modalidad de una página; ~+7 s por página adicional de paginación. Suite completa validada: 5 modalidades, 55 filas, 45,2 s en UNA llamada.
- Con `agent.run_budget_seconds: 1800` (SKY-HERMES-BUDGET01) hay margen amplio para la candidata y sus reintentos.

**Validación de la candidata (evidencia, 20/12/2026)**:
- Comparativa estable vs candidata en modalidad `sin_asignar`: resultados idénticos.
- Suite candidata 5/5 modalidades `ok`, incluyendo `mis_criticas` (adición solicitada en la validación; no existe en v2.2.0), paginación de `grupos` con 3 páginas y bordes continuos sin duplicados, y coherencia de la lista de grupos dinámicos.
- Deficiencias corregidas respecto a la primera versión candidata: modalidad parametrizada, validación de breadcrumb por cláusulas esperadas/prohibidas por modalidad, sin truncado de filas, cobertura de agregados explícita, gates de estado estrictos (nunca `ok` con discrepancias de recuento) y manejo de pérdida/re-render del formulario tras vault.
- Tests sintéticos superados: regex de recuento, gate de estado, cobertura de agregados y orden de salida.
- Bugs hallados por la propia regresión (corregidos antes de instalar): llaves espurias del f-string en la construcción del regex de recuento; lectura prematura del recuento tras paginar (falso `count_drift`, fix: poll hasta reaparición).

**Clean install**: reproducir el patrón — skill estable (selección automática) + skill lab (petición expresa) con script consolidado de una llamada; validar en vivo recuento/breadcrumb/paginación antes de aceptar una candidata; dejar la prueba de caducidad pendiente hasta caducidad natural. Detalle operativo en la propia skill `incidencias-pendientes-lab`.

### SKY-AUTH03 — Reutilización de procedimiento vía script asociado a la skill (lab) — 20/12/2026

**Autorización**: SKY-AUTH03 (20/12/2026); adaptación autorizada exclusivamente de la skill `incidencias-pendientes-lab` a candidata v2.3.0. La estable `incidencias-pendientes` (v2.2.0) queda INTACTA. NO promocionar todavía; la selección automática sigue siendo la estable.

**Actualización (20/12/2026)**: la candidata fue promocionada como estable v2.3.0 el mismo día tras pasar las pruebas de las cinco modalidades; ver sección SKY-AUTH04. La estable v2.2.0 quedó respaldada como rollback.

**Mecanismo nativo evaluado (sin nuevos motores/plugins/MCP)**:
- `agent_helpers.py` del workspace del navegador: auto-import nativo en cada `browser_exec`, pero el workspace es por tarea (`_workspace_dir(task_id)`) y NO persiste entre conversaciones → descartado para este fin.
- Vía adoptada: script asociado a la skill (`scripts/incislab.py`), persistente por perfil, ejecutado mediante un loader fijo de ~14 líneas en UNA llamada `browser_exec`. El procedimiento validado v2.2.1 se conservó byte-idéntico (8.259 bytes, sha256 `4a7a7053fc980b434c4e9c1e6134de19b400861755de0dce1469c002aae0c4d0`, permisos 444).
- Gates del loader (obligatorios): modalidad dentro de los valores permitidos; permisos 444; integridad sha256; plantilla `MODES` única. Todas las validaciones de la candidata (breadcrumb EXPECT/FORBID, recuento, paginación, orden, gates de estado) y el flujo de vault nativo (`browser_vault`) se conservan íntegros en el script.
- Escrituras realizadas con las herramientas nativas trazadas de Hermes: `skill_manage` con aprobación nativa (`skills.write_approval` activo, revisión `/skills pending`); la guía vía repo.

**Medición en conversación nueva (`hermes chat -q`, 3 ejecuciones, modalidad `sin_asignar`)**: Duration 20 s / 12 s / 17 s; navegador 6,3-7,1 s; resultado idéntico al validado (ok, n=1). Referencias: 31,7 s candidata con regeneración inline del código; 19,2 s estable v2.2.0. Código generado por consulta: ~450 bytes frente a ~8,3 KB.

**Restauración en clean install (skill + script asociado)**:
1. Respaldo previo según convención existente: copia privada del directorio completo `/root/.hermes/skills/web/incidencias-pendientes-lab/` (`SKILL.md` + `scripts/incislab.py`) en `/root/skynet-backups/` con SHA256SUMS. El script NO se sube a GitHub (contiene identificadores corporativos); en GitHub solo vive esta documentación.
2. Restauración: copiar el directorio completo de vuelta a `/root/.hermes/skills/web/incidencias-pendientes-lab/`.
3. Integridad: `sha256sum scripts/incislab.py` debe coincidir con `4a7a7053fc980b434c4e9c1e6134de19b400861755de0dce1469c002aae0c4d0`.
4. Permisos: `SKILL.md` 644; `scripts/incislab.py` 444 (solo lectura).
5. Prueba de humo: `/incislab` modalidad `sin_asignar` → UNA llamada `browser_exec`, gates del loader OK, `status=ok`.
6. La estable se restaura por su propia vía (respaldo existente); no modificarla desde la lab. Si el script cambia de versión legítimamente, actualizar el `SHA` del loader y revalidar antes de usarlo.

### SKY-AUTH04 — Promoción de la candidata v2.3.0 a skill principal `incidencias-pendientes` — 20/12/2026

**Autorización**: usuario (20/12/2026): «Consolidación y aceptación final. Autorizo preparar la promoción de la candidata v2.3.0 como skill principal incidencias-pendientes»; promocionar mediante el mecanismo nativo de aprobación solo si las pruebas son correctas. Predecesora: SKY-AUTH03. Condiciones: conservar todas las restricciones de ámbito, validaciones, paginación y seguridad; no incluir información corporativa en GitHub; no iniciar nuevas investigaciones.

**Qué se promovió (20/12/2026)**:
- La skill estable `incidencias-pendientes` pasó de v2.2.0 a **v2.3.0 (definitiva)**: selección automática por frases naturales («mis incis», «incis asignadas a mí», «incis sin asignar», «las de mis grupos», «incidencias críticas», «mis críticas»), sin exigir alias ni mencionar el nombre de la skill; el alias `/incis` queda como atajo opcional.
- La candidata `incidencias-pendientes-lab` queda como registro histórico (solo ejecución bajo petición expresa, `/incislab`).
- Sin cambios respecto a v2.2.0: política de alcance (solo mis grupos con filtro dinámico / mi usuario; nunca consulta global ni de todo el tenant; sin asignar siempre acotado), plantillas fijas dentro del script, gates del loader (modalidad permitida, permisos 444, sha256, plantilla MODES única), breadcrumb EXPECT/FORBID por modalidad, recuento, paginación (`sysparm_first_row` + `ORDERBYnumber`), gates de estado estrictos, vault nativo (`browser_vault`) con un solo intento de login y enmascarado en chat.
- El script `scripts/incislab.py` se copió byte-idéntico desde la candidata a la skill estable (mismo sha256 `4a7a7053…0c4d0`, permisos 444): copia de un artefacto ya aprobado en SKY-AUTH03, sin cambios de contenido. El SKILL.md anterior queda como `SKILL.md.bak-v2.2.0` dentro del directorio.

**Pasos ejecutados (orden)**:
1. Respaldo completo previo a tocar nada: `/root/skynet-backups/incidencias-promocion-20261220-111231/` (`stable-v2.2.0/` + `lab-v2.3.0/` + `SHA256SUMS`). Verificado: `sha256sum -c` OK; prueba de restauración `cp -a` a directorio temporal + `diff -r` OK; permisos del script preservados (444).
2. Pruebas de la candidata antes de promocionar: cinco modalidades en UNA llamada `browser_exec` — 5/5 `ok`, 56 filas (8+1+46+1+0), `grupos` con 3 páginas sin duplicados y coherencia de grupos dinámicos. Wall-clock 46,5 s (6,7-20,0 s por modalidad según páginas).
3. Promoción mediante el mecanismo nativo de aprobación de Hermes: `skill_manage` stageó la escritura (pendiente `28d43d0e`); aplicada con `/skills approve` en el REPL interactivo (sin tmux: PTY background + `process_manage`).
4. Selección automática verificada en conversaciones nuevas (`hermes chat -q`, frases naturales sin alias ni nombre de skill): «Mírame mis incis» → `mis_incis` n=8 (49 s); «Mírame las incidencias críticas» → `criticas` n=1 (19 s); «Mírame incis sin asignar» → `sin_asignar` n=1 (14 s). Modalidad y resultado correctos en 3/3.
5. Documentación en esta guía y commit; sin información corporativa en el repo (instancia, sys_id, grupos, handle de vault y nombres de usuario omitidos).

**Rollback a v2.2.0**:
1. Copiar `/root/skynet-backups/incidencias-promocion-20261220-111231/stable-v2.2.0/` de vuelta a `/root/.hermes/skills/web/incidencias-pendientes/` (SKILL.md 644 + SKILL.md.bak-v2.1.0) y eliminar `scripts/` (no existía en v2.2.0). También hay copia dentro del directorio: `SKILL.md.bak-v2.2.0`.
2. Integridad: `sha256sum SKILL.md` = `54be52cd628be665329a70233826f02c74dbd9c43c95e8692729a845a7290782`.
3. Prueba de humo: «mis incis» o `/incis` → flujo v2.2.0 (3 llamadas navegador) con resultado correcto.
(`lab-v2.3.0/` conserva la candidata pre-promoción por si se necesita revalidar.)

**Pendiente expreso**: la validación del relogin optimizado tras caducidad natural SIGUE PENDIENTE (rama no destructiva; no cerrar la sesión a propósito para probarla). Si la sesión caduca antes de validarla, usar el procedimiento conocido de autenticación de la estable v2.2.0 (documentado en la sección de autenticación del SKILL.md promovido). Al validarla, actualizar esta guía y la sección de autenticación de la skill.

**Clean install (versión definitiva)**: restaurar la skill estable `incidencias-pendientes` v2.3.0: `SKILL.md` (644) + `scripts/incislab.py` (444, sha256 `4a7a7053fc980b434c4e9c1e6134de19b400861755de0dce1469c002aae0c4d0`). El script NO va a GitHub (contiene identificadores corporativos); esta documentación es el único artefacto en el repo. La candidata `incidencias-pendientes-lab` es opcional (registro histórico, mismo script). El alias nativo `/incis` → `/incidencias-pendientes` en config.yaml es opcional: la selección automática funciona sin él.
