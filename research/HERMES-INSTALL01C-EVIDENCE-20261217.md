# HERMES-INSTALL01-C — Consolidación de evidencia interna (inspección de los 7 LXC)
Fecha: 2026-12-17 UTC. Estado: análisis completado sobre evidencia del operador.

Fuentes: /root/skynet-install01-c-evidence.tar.gz → 5 salidas preservadas en research/artifacts/install01c-evidence/:
- skynet-install01-c1-audit.txt (347 l.): CT102/250/253/256/257/259/260 — sistema, servicios, puertos, runtime Python, /opt, Docker.
- skynet-install01-c2-audit.txt (94 l.): metadatos systemctl show de las 10 unidades propias (FragmentPath, DropInPaths, EnvironmentFiles, User).
- skynet-install01-c2b-audit.txt (217 l.): definición systemd completa + ejecutable real resuelto por unidad.
- skynet-install01-c3a-audit.txt (64 l.): versiones y commits de cada componente.
- skynet-install01-c3b-audit.txt (478 l.): estado git, binarios, fuente TEI e inventarios pip freeze de 4 venvs.

Docker: sección vacía en los 7 CT y-confirmación adicional del operador: ninguno de los nueve LXC activos de prxsky1 tiene Docker en PATH. Conclusión anterior errónea: no existe despliegue Docker en los LXC inspeccionados; todo es nativo systemd. Alcance acotado (INSTALL01-D): VMs 100/205/254/258 y prxovi1 sin evidence sobre Docker.

## 1. Correcciones a conclusiones anteriores

1. CT257 Open WebUI: NO es Docker. Nativo: unidad open-webui.service, venv /opt/open-webui-venv con Python 3.12.16 gestionado por uv (/root/.local/share/uv/python/cpython-3.12.16-linux-x86_64-gnu), open-webui==0.14.0, bind 0.0.0.0:8080, EnvironmentFile /etc/open-webui/open-webui.env, UMask=0077, datos en /opt/open-webui-data. 268 paquetes en el venv (incl. torch 2.15.0 + stack nvidia-cu13).
2. CT102 SearXNG: NO es Docker. Nativo: searxng.service con gunicorn del venv /usr/local/searxng/venv (Python 3.13.5), app en /usr/local/searxng/app (repo git con ownership "dubious" → versión/commit NO capturados), bind 192.168.0.168:8080, usuario searxng. Existe /opt/openserp (contenido sin inspeccionar).
3. CT256 TEI: build desde fuente; NO se evidenceció paquete deb (no hay salida dpkg en el tar). text-embeddings-router 1.8.2, repo git d7af1fcc509902d8cc66cebf5a61c5e8e000e442 con Cargo.lock (148K) en /opt/tei/src; binario activo /opt/tei/ort/bin/text-embeddings-router (backend ORT); logs de build cpu/ort/gpu presentes; modelo bge-m3 (y bge-reranker-v2-m3, mmarco-minilm) en /opt/tei/models. Sistema operativo distinto: Debian 12 bookworm, Python sistema 3.11.2.
4. CT259 Hound: NO hay servicio hound independiente. Lo operativo es donsetch-mcp.service (binario Rust /opt/donsetch-lab/v5.7.13/donsetch, "DonSeTch Hound native MCP HTTP server", mcp --http en 192.168.0.173:8765, usuario donsetch) + forage.service. hound-lab/ existe (usuario hound) sin servicio asociado → clasificar lab/histórico hasta recuperar su propósito.
5. CT259 Forage: CONFIRMADO operativo. forage.service, venv /opt/forage/venv (Python 3.13.5, 78 paquetes: playwright 1.65.3, scrapling 0.5.3, trafilatura 2.4.0…), usuario forage, EnvironmentFile /etc/forage/forage.env, bind 0.0.0.0:3672, repo git ead0b213e09a02b9673003701f94783c71c3f742.
6. CT256 puertos: ss muestra text-embeddings escuchando en 0.0.0.0:6381 (tei-cpu, pid 87636) y en 192.168.0.171:6382 (reranker transitorio, pid 64199). La sonda previa desde prxsky1 a 6381 informó "sin respuesta": el socket está abierto pero el proceso puede no responder HTTP → posible hang; no cerrarse a que el servicio está caído sin nueva sonda desde el propio CT.
7. QMD K22-A — aclaración de líneas (inconsistencia 47 vs 127): 47 = líneas del primer hunk del parche (bloque función normalizePassagePhrase, @@ -5411,6 +5411,53 @@ → 47 líneas nuevas); 127 = líneas totales del fichero .patch preservado. Ambas cifras son correctas para lo que describen.

## 2. Procedencia del binario operativo de Basalt (CT250) y override systemd

Cadena completa verificada:
- Unidad: /etc/systemd/system/skynet-inference.service, enabled+active, WorkingDirectory=/opt/basalt-ada, sin User (root).
- ExecStart base: /opt/basalt-ada/bin/basalt serve --config /root/skynet-lab/b15d-operational.json --max-running 1 --health-loading 503
- Override: drop-in /etc/systemd/system/skynet-inference.service.d/90-lab-concurrency.conf vacía ExecStart y lo reemplaza por el mismo comando con --max-running 8 (concurrencia de laboratorio). El override es parte del estado operativo actual: sin él, Basalt serviría con 1 sola petición simultánea.
- Ejecutable real: /usr/bin/python3.13 → /opt/basalt-ada. El lanzador /opt/basalt-ada/bin/basalt es un entry point Python ejecutado por el Python del SISTEMA (3.13.5), no por un venv ni por el runtime gestionado de Hermes. CORRECCIÓN INSTALL01-D (operador): el Python es solo el servidor HTTP; la inferencia la realiza un motor ELF nativo como proceso hijo (binarios compilados de /opt/basalt-ada/bin). Árbol de procesos en vivo: pendiente ps/tree del operador.
- Repo origen: /opt/basalt-ada, git 4dfb546fd5e678a5f30f286abe469575a463f9b2, con bin-multi/ SIN rastrear en git.
- Binarios compilados: bin-multi/ (78M en disco; contiene basalt de 137M, sparse) y bin/ (153M: basalt 136M + basalt.before-restore 137M). PROCEDENCIA RECUPERADA (INSTALL01-D): build desde https://github.com/KurrynDev13/Basalt-Ada.git --depth 1, CUDA 13.5, arch 89, Release, BASALT_MODELS qwen4exp(/;qwen35) — build-basalt.sh, CMakeCaches, logs de build y config operativa preservados en research/artifacts/install01d-basalt/.
- Config operativa /root/skynet-lab/b15d-operational.json (729 B, 16-dic 22:20): NO capturada → recuperación prioritaria (define modelo, contexto y parámetros de serve).
- El proceso que escucha en :8134 (pid 139588) es el MainPID de skynet-inference.service: confirmado que Basalt operativo = este servicio, y llama.cpp en CT250 queda como build/histórico (3 directorios: llama.cpp, llama.cpp-moe-graph, llama.cpp-v1.1.1).

## 3. Carácter transitorio del reranker TEI (CT256)

tei-reranker-bge-2048-lab.service:
- UnitFileState=transient, FragmentPath=/run/systemd/transient/... — creada programáticamente vía API systemd (systemd-run o equivalente); NO existe fichero de unidad en disco y NO sobrevive a reinicios del CT.
- Recursos: MemoryMax=10737418240 (10 GiB), CPUQuota=400%.
- ExecStart no visible en la salida (unidad transient sin definición capturada) → el comando exacto de arranque (modelo bge-reranker-v2-m3, puerto 6382, bind 192.168.0.171) debe recuperarse de historial/scripts del operador antes de que el CT se reinicie.
- Clasificación: servicio experimental/lab. No reproducir como unidad permanente; documentar que su continuidad depende de relanzarlo manualmente.
- tei-gpu.service: disabled (histórico/alternativo GPU). tei-cpu-candle.service.bak en /opt/tei: variante candle histórica.

## 4. Clasificación de servicios (operativos / históricos / alternativos / experimentales)

Operativos (enabled+active, parte del estado actual a preservar):
- CT102: searxng.service. CT250: skynet-inference.service (+drop-in 90-lab-concurrency). CT253: vision-lfm.service. CT256: tei-cpu.service. CT257: open-webui.service. CT259: forage.service, donsetch-mcp.service. CT260: open-terminal.service.

Históricos (disabled, no reproducir sin decisión):
- CT250: 9 unidades llama-server-* (llama-server, bf16, bonsai, coder, gemma, gemma-optimized, gptoss, gptoss-optimized, lfm-qad) — todas enabled en disco pero disabled; sustituidas por skynet-inference.
- CT256: tei-gpu.service (disabled).

Alternativos (variantes de implementación):
- CT256: tei-cpu-candle.service.bak (backend candle frente a ORT). CT250: bin-multi/ vs bin/ (dos compilaciones de basalt, 137M vs 136M+before-restore).

Experimentales/transitorios (NO persisten, no reproducir como estado objetivo):
- CT256: tei-reranker-bge-2048-lab.service (transient). CT259: donsetch-fix02-final.service, donsetch-test-fix01.service (transient).
- CT259 directorios: donsetch-dev, donsetch-lab, donsetch-tests, donsetch-source-v5.7.13, hound-lab, qmd-dev, qmd-runtime, qmd-validation (usuario qmd-test) — entorno de desarrollo/validación QMD y DonSeTch, distinto del servicio QMD de CT251.
- CT257: skynet-agent-benchmark (modo 700), skynet-branding + skynet-branding-backup-20261206-234121.

## 5. Fichas de reconstrucción nativa por componente

Formato: identidad → evidencia capturada → procedimiento nativo → lagunas. Ninguna reconstrucción usa Docker.

### 5.1 SearXNG (CT102)
- Identidad: searxng.service; gunicorn --workers 2 --bind 192.168.0.168:8080 --timeout 30 searx.webapp:app; venv /usr/local/searxng/venv (Python 3.13.5); app /usr/local/searxng/app; usuario/grupo searxng; NoNewPrivileges.
- Capturado: definición de unidad completa, inventario pip (33 pkg: Flask 3.1.3, gunicorn 27.0.0, curl_cffi 0.17.0, valkey 6.1.1…).
- Reconstrucción nativa: usuario searxng; clon de SearXNG (versión a confirmar) en /usr/local/searxng/app; venv + instalación desde inventario (referencia, no determinista); settings.yml a recuperar; unidad tal cual se preservó.
- Lagunas: versión/commit de SearXNG (git dubious ownership → requiere git config --global --add safe.directory en el CT, decisión del operador); settings.yml; rol de /opt/openserp.

### 5.2 Basalt (CT250) — mayor prioridad
- Identidad: skynet-inference.service + drop-in 90-lab-concurrency.conf; /opt/basalt-ada/bin/basalt serve --config /root/skynet-lab/b15d-operational.json --max-running 8 --health-loading 503; servidor HTTP Python (sistema 3.13.5) + motor de inferencia ELF nativo hijo (corrección INSTALL01-D); git 4dfb546.
- Capturado: unidades+drop-in completas, lista bin-multi/bin con tamaños, commit git, puerto/proceso. RECUPERADO (INSTALL01-D): b15d-operational.json íntegro (729 B), build-basalt.sh (repo Basalt-Ada, CUDA 13.5, arch 89), CMakeCaches, perfil qwen4exp-40x256.prof, logs de build → research/artifacts/install01d-basalt/.
- Reconstrucción nativa (migración a skynet-inference): clon https://github.com/KurrynDev13/Basalt-Ada.git (o tag/commit equivalente a 4dfb546 si el repo público divergió — verificar); build con build-basalt.sh; unidad base + drop-in; config b15d-operational.json (preservada); SHA256 del artefacto .basalt pendiente.
- Lagunas: SHA256 del artefacto .basalt y GGUF origen; árbol de procesos en vivo (Python ↔ ELF hijo); dependencias Python del wrapper HTTP (sistema 3.13.5 — pip freeze pendiente); estado de gpu-inference-lab/, strata/, skynet-benchmark/, llama.cpp-v1.1.1.

### 5.3 Vision LFM (CT253)
- Identidad: vision-lfm.service; /opt/llama.cpp/build/bin/llama-server -m /opt/modelos/lfm/LFM2.5-VL-3B-Q4_K_M.gguf --mmproj /opt/modelos/lfm/mmproj-LFM2.5-VL-3B-Q8_0.gguf --host 0.0.0.0 --port 8080 -c 8192 -t 6 -ngl 0 --no-mmproj-offload; Restart=on-failure.
- Capturado: unidad completa, versión llama.cpp 1.0.0-dev commit 7e960f40fb0bd2eede76406f807d6bc3f7aa339c (GNU 14.2.0), modelos con tamaños (1.6G Q4_K_M + 557M mmproj Q8_0).
- Reconstrucción nativa: build llama.cpp@7e960f4 (CPU, sin CUDA); descargar/recuperar los dos GGUF (SHA256 pendiente); unidad tal cual.
- Lagunas: SHA256 de los GGUF; confirmación de si el build tiene alguna flag custom (version string es dev/build 1).

### 5.4 TEI embeddings (CT256)
- Identidad: tei-cpu.service (WorkingDirectory /opt/tei, Restart=on-failure); binario /opt/tei/ort/bin/text-embeddings-router 1.8.2; fuente git d7af1fc + Cargo.lock; bind 0.0.0.0:6381; Debian 12.
- Capturado: fragmento de unidad (SIN ExecStart), binario, fuente, logs de build, modelo bge-m3.
- Reconstrucción nativa: Debian 12; toolchain Rust; clon TEI@d7af1fc + Cargo.lock preservado; build con backend ORT (logs build-cpu-ort.log como referencia); unidad completa a recuperar (ExecStart con args de modelo/puerto); modelo bge-m3 (tamaño/hash pendiente).
- Lagunas: ExecStart completo de tei-cpu.service; argumentos (ruta modelo, puerto, flags); tamaño y verificación de SHA256 de bge-m3 (la matriz de INSTALL01-B registra SHA256 históricos b5e0ce34.../ONNX desde documentación previa: confirmar en vivo); unidad tei-gpu disabled (¿valor histórico?); tei-cpu-candle.service.bak.

### 5.5 Open WebUI (CT257)
- Identidad: open-webui.service; /opt/open-webui-venv/bin/open-webui serve --host 0.0.0.0 --port 8080; open-webui==0.14.0; Python 3.12.16 (uv); EnvironmentFile /etc/open-webui/open-webui.env; UMask=0077; datos /opt/open-webui-data.
- Capturado: unidad completa, inventario pip (268 pkg), versión.
- Reconstrucción nativa: Python 3.12.16 (uv o equivalente); venv + open-webui==0.14.0; inventario como referencia (no determinista: incluye torch+nvidia cu13, pesado); unidad tal cual; env saneado a recuperar; base de datos de /opt/open-webui-data a preservar.
- Lagunas: contenido de open-webui.env (posibles secretos → sanear antes de git); DB y uploads de open-webui-data; skynet-branding; skynet-agent-benchmark.

### 5.6 Forage + DonSeTch MCP (CT259)
- Forage: forage.service; /opt/forage/venv/bin/python -m app.main; usuario forage; EnvironmentFile /etc/forage/forage.env; RuntimeDirectory/StateDirectory forage; NoNewPrivileges, PrivateTmp, TasksMax=1024, UMask=0027; bind 0.0.0.0:3672; git ead0b21. Capturado: unidad completa + inventario pip (78 pkg).
- DonSeTch MCP: donsetch-mcp.service; /opt/donsetch-lab/v5.7.13/donsetch mcp --http --host 192.168.0.173 --port 8765; usuario donsetch; EnvironmentFile /etc/donsetch/mcp.env; UMask=0077; binario Rust 5.7.13 (git a4bad42, features http+ocr, pdfium estático chromium/7809). Actualización disponible 5.7.13→5.7.15 NO aplicada (fuera de alcance).
- Reconstrucción nativa: forage desde git ead0b21 + venv (inventario referencia); donsetch: binario compilado x86_64-unknown-linux-gnu — reconstruir desde source-v5.7.13 o recuperar binario; unidades tal cual.
- Lagunas: forage.env y mcp.env (saneados); estado /var/lib/donsetch-lab; contenido de qmd-validation/qmd-runtime; propósito de hound-lab.

### 5.7 Open Terminal (CT260)
- Identidad: open-terminal.service; /opt/open-terminal/venv/bin/open-terminal run --host 192.168.0.174 --port 8000; open-terminal==0.19.2; usuario root; EnvironmentFile /etc/open-terminal/service.env; LibreOffice 26.8.3.1 instalado; puertos locales 39281/41569/44385.
- Capturado: unidad completa + inventario pip (49 pkg: PyAutoGUI, mss, dbus-next…).
- Reconstrucción nativa: venv + open-terminal==0.19.2; LibreOffice del repo Debian 13; unidad tal cual; env a recuperar.
- Lagunas: service.env; /opt/skynet-office (contenido); relación open-terminal ↔ skynet-office.

## 6. Inventarios de dependencias Python (preservados por separado)

infra/python/inventory-{searxng-ct102,open-webui-ct257,forage-ct259,open-terminal-ct260}.txt:
- 33 / 268 / 78 / 49 paquetes respectivamente, con versión de Python de cada venv.
- Naturaleza: snapshot pip freeze puntual de venvs EN EJECUCIÓN. NO son lockfiles reproducibles: sin hashes, sin metadatos de resolución, sin markers de entorno. Uso: referencia de reconstrucción y detección de deriva. Los lockfiles reproducibles que SÍ existen: requirements-haystack.lock (CT251), requirements-qmd-structure.lock (CT255) y Cargo.lock de TEI (CT256, 148K, pendiente de copiar al repo).
- Runtime Hermes (CT251) y QMD (CT255) NO están en esta evidencia: sus lockfiles ya preservados no se tocan. CT256 Python sistema 3.11.2 (bookworm) y CT250 entry point Basalt sobre Python sistema 3.13.5: sin venv propio detectado.

## 7. Configuraciones, scripts y artefactos todavía por recuperar

Prioridad ALTA (bloquean reconstrucción):
1. ~~b15d-operational.json (CT250)~~ — RECUPERADO (INSTALL01-D): preservado íntegro en research/artifacts/install01d-basalt/b15d-operational.json (729 B).
2. ExecStart completo de tei-cpu.service + comando de arranque del reranker transitorio (CT256) — antes de cualquier reinicio del CT.
3. Cargo.lock de TEI (CT256 /opt/tei/src/Cargo.lock, 148K) — copiar al repo (texto, sin secretos).
4. SHA256 de GGUF/modelos: LFM2.5-VL-3B-Q4_K_M + mmproj Q8_0 (CT253), bge-m3 (CT256), artefacto .basalt Qwen4-35B-A3B-UD-Q4_K_XL-v3-DFlash2 + GGUF origen (CT250).

Prioridad MEDIA:
5. EnvironmentFiles: /etc/open-webui/open-webui.env, /etc/forage/forage.env, /etc/donsetch/mcp.env, /etc/open-terminal/service.env — SANEADOS (sin secretos) antes de preservar; sin sanear NO entrar en git.
6. Versión/commit SearXNG (CT102) + settings.yml + rol de /opt/openserp.
7. ~~Procedencia de bin-multi/bin de Basalt~~ — RECUPERADA (INSTALL01-D): build desde github.com/KurrynDev13/Basalt-Ada (build-basalt.sh + CMakeCaches preservados). Pendiente: pip freeze del wrapper Python del sistema en CT250.
8. Datos persistentes: /opt/open-webui-data (DB), /var/lib/donsetch-lab, /opt/tei/models (tamaños+hashes), skynet-branding (CT257).
9. tei-cpu-candle.service.bak y unidad tei-gpu disabled (CT256) como registro histórico.

Prioridad BAJA:
10. Contenido de donsetch-dev/tests, qmd-dev/runtime/validation, hound-lab, gpu-inference-lab, strata, skynet-benchmark, skynet-office (CT260), skynet-agent-benchmark (CT257).
11. Confirmar si las 9 unidades llama-server-* de CT250 merecen preservación textual (son pequeñas) o descarte.

## 8. Revisión de secretos de la evidencia

- Scan de los 5 ficheros de evidencia (patrones: asignaciones api_key/token/secret/password con valor ≥12 chars, Bearer, ghp_, github_pat_, AKIA, BEGIN PRIVATE KEY): SIN coincidencias (EVIDENCE_CLEAN).
- La evidencia NO incluye contenido de los EnvironmentFiles (solo sus rutas) → no hay secretos operativos en lo publicado.
- Scan de los diffs de 31fac3e/6c7cdcd/b0c2526/fa90d32 con patrón estricto (claves privadas, gh_, github_pat_, AKIA, sk-): 1 coincidencia = el propio texto del informe de revisión que nombra los patrones (falso positivo). Sin secretos.
- RE-EJECUCIÓN verificable (INSTALL01-D, 2026-12-17): grep estricto explícito sobre research/artifacts/install01c-evidence/ e infra/python/inventory-*.txt publicados → sin coincidencias (exit 1). Artefactos install01d-basalt/ escaneados igual (texto + strings sobre el binario .prof) → limpio. El escaneo original de la evidencia se apoyaba en un marcador de salida (EVIDENCE_CLEAN) de comando truncado; esta re-ejecución cierra la verificación.

## 9. Estado de compresión (registro, sin acción)

CTX-COMP04: umbral threshold_tokens=106496 APLICADO en evaluación (cambio posterior al documento CTX-COMP03-B, que lo listaba como candidato no aplicado). Resto de la configuración aceptada (81920 → valores CTX-COMP03-B) según documento correspondiente. No modificar ni ejecutar compactación manual desde esta sesión.

## 10. Pendientes que siguen requiriendo operador/decisión

1. Recuperar los 4 artefactos de prioridad ALTA (§7).
2. Decidir preservación de datos persistentes (open-webui-data, donsetch-lab, modelos) y destino (git solo texto/manifests; binarios grandes → PBS externo o copia controlada).
3. Backup del job disabled y PBS-BCK2TB (403 MCP) siguen abiertos desde INSTALL01-B.
4. Exportar skills/plugins Hermes saneados (CT251).
5. Reconstrucción de servicios: FUERA DE ALCANCE de esta tarea (solo documentación).