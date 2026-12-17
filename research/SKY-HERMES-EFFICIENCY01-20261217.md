# EFFICIENCY01 — cierre operativo y contrato de reinstalación
Fecha 2026-12-17. Estado: limpieza funcional aceptada; reconstrucción limpia y calidad técnica compleja pendientes. No ejecutar cambios de producción desde este documento sin autorización. GitHub es fuente de verdad; este documento prevalece sobre snapshots anteriores de Hermes.

## 1. Qué reinstalar y qué no
| Elemento | Decisión |
|---|---|
| Hermes 1.0.5 stable e84079c39520 | Restaurar mediante instalador nativo; Python gestionado 3.14.9; no copiar venv antiguo |
| Basalt qwen4-base NVFP4/DFlash2 | Receta ADA02 vigente; 131072 contexto, 8 slots, reasoning budget 16384, effort low |
| QMD nativo MCP | Restaurar conexión HTTP; no intermediario Haystack |
| qmd-retrieval | Restaurar skill completa versionada, verificar hash |
| SOUL, MEMORY, USER | Restaurar identidad aprobada, actualizar entrada QMD como abajo; exportar archivos reales antes de retirar CT |
| DonSeTch 5.7.13 | Restaurar plugin nativo fijado a a4bad421, binario local y navegador |
| web.backend | donsetch |
| web-searxng | Deshabilitar; no instalar servicio SearXNG para Hermes |
| hermes-verifier 0.4.1 | No instalar; excluir configuración auxiliary.skynet_verifier y proveedor GPT-OSS histórico si no tiene otros consumidores |
| grounded-citations | Deshabilitar skill bundled mediante configuración nativa, no borrar paquete |
| skynet-knowledge | No recrear MCP Haystack histórico |
| CT259 DonSeTch HTTP | Conservar operativo para OWUI hasta validar sustitución; consolidación candidata |
| Forage, Haystack, Hayhooks, OpenSearch, RAGFlow, TEI | Excluir del objetivo; TEI retirada condicionada a validación QMD nativo y auditoría de consumidores |
| Otros plugins bundled | No deshabilitar indiscriminadamente: registrados no equivale a utilizados |
No instalar DMTP, parches nuevos, adaptadores remotos propios ni duplicados experimentales. No eliminar CT/servicios ni backups en esta fase.

## 2. QMD: configuración y receta
Actual CT251 endpoint http://192.168.0.165:8181/mcp; QMD 2.9.0 K22-A, parche dist/store.js ya preservado (research/artifacts/qmd-k22a/), CPU QMD_FORCE_CPU=1; índice k18 ampliado 118805 entradas/11 colecciones, no contar entradas como PDF. Servicio skynet-qmd-mcp.service, firewall infra/nft/qmd-mcp.nft. No reproducir índice de laboratorio sobre producción. Migración de corpus y embeddings/reranker nativos pendiente.
En shell login de Hermes (pct exec 251 -- bash -ls para heredoc; bash -s no carga PATH):
- hermes mcp add qmd http://192.168.0.165:8181/mcp (adaptar dirección nueva; no crear token innecesario si endpoint no requiere auth; alta anterior aceptó prompt de auth y dejó MCP_QMD_API_KEY, limpiar tras auditar sin mostrar valor).
- hermes mcp disable skynet-knowledge (solo si existe en migración; instalación nueva no crearlo).
- hermes mcp test qmd; verificar status/query/get/multi_get/metadata y demás herramientas disponibles.
- Restaurar research/artifacts/hermes-efficiency01/qmd-retrieval/SKILL.md en HERMES_HOME/skills/research/qmd-retrieval/SKILL.md. Archivo archivado ea05455; SHA256 instalado reportado 01e0be8643546ab6fabd52df9f15d39b2052aa5517b5640b9a283aaf9d9e2155; comparar copia de repo con CT antes de migrar. Skill aprobada 684285d5; descripción <=60 caracteres. No instalar skill oficial antigua QMD con nombres de herramientas obsoletos ni qmd-workspaces.
- Restaurar SOUL y MEMORY de awareness01, pero sustituir la entrada QMD por: 
  QMD = local technical knowledge via native QMD MCP. Always load skill qmd-retrieval before querying QMD. Use the appropriate product/version collection and retrieve evidence with source and page references. QMD is not a web search or ingestion tool.
  MEMORY completa actual 1654 caracteres, límite 2200; USER intacto. Backup MEMORY.md.bak-efficiency01-20261217-111604. SOUL no modificado. No añadir reglas Oracle específicas al prompt.
- hermes skills config (interactivo: All platforms/global, desmarcar solo grounded-citations, guardar; no usar opt-out). Verificar qmd-retrieval habilitada y grounded-citations deshabilitada.
- Nueva sesión para cargar memoria y skills.
Contrato retrieval: searches:[{type:"lex",query:"\"RECOVER TABLE\""}], collections:["oracle-19c"], rerank:false, limit:5 según skill; query string y searches mutuamente excluyentes. Tipos lex/vec/hyde; intent opcional para búsqueda tipada. query string dispara autoexpansión interna y rerank por defecto; no usar para primera búsqueda léxica CPU. Recuperar evidencia get/multi_get, ampliar progresivamente, citar fuente y distinguir pdf_index cero-based de página física y folio impreso. No confundir esquema de metadata match (objeto) con array. No modificar código QMD para esta optimización.
Direct MCP lex prueba B12 1.162 s, 10 hits manual E96241-23 cap22, pdf_index 558–567; get necesario. B8 query automática timeout 300s, CPU expansión 1.7B saturó 4 CPUs; no atribuir a Win11 (incidencia independiente, login interactivo restauró MCP test 1239ms). QMD no es conversor ni buscador web.

## 3. DonSeTch: receta y configuración
Plugin nativo upstream dondai44423/donsetch/hermes-plugin; comando de instalación catalogado previamente: hermes plugins install dondai44423/donsetch/hermes-plugin. No instalar latest sin comprobar pin. Instancia efectiva git pinned@a4bad421 v5.7.13; recuperar procedimiento exacto de pin y checksum release/binario antes de destruir CT (pendiente; no inventar flags). Binario /opt/donsetch/v5.7.13/donsetch; BladeBro /opt/donsetch/v5.7.13/bladebro v4.9.1 (4a44505-dirty); Chromium 156.0.8078.149 observado. Actualización 5.7.15 disponible, NO aplicada. No usar auto-install/auto-update.
Configuración nativa del plugin (hermes plugins config donsetch):
```yaml
plugins:
  entries:
    donsetch:
      settings:
        binary_path: /opt/donsetch/v5.7.13/donsetch
        auto_install: false
        auto_update: false
        replace_builtin_web: false
        seed_starter_skill: true
        request_timeout_s: 120
web:
  backend: donsetch
  search_backend: ''
  extract_backend: ''
  extract_char_limit: 15000
  keyless_fallback: true
  keyless_rescue: true
  provider_tier: {}
  cache_enabled: true
  cache_ttl_minutes: 20
  cache_exempt_hosts: []
```
Fragmento, no reemplazar config.yaml completo. Fallback/rescue conservados: DonSeTch seleccionado, no garantía de exclusividad de todos los proveedores en caso de fallo. replace_builtin_web=false conserva web_search/web_extract; no habilitar override ni desactivar web. Tools directas DonSeTch siguen presentes. Starter skill donsetch disponible. Recuperar skill y configuración efectiva saneada antes de migrar.
Comandos aplicados y comprobados:
```sh
hermes config set web.backend donsetch
hermes plugins disable web-searxng
hermes plugins disable hermes-verifier
hermes gateway restart
hermes config get web
hermes plugins list --plain | grep -Ei 'donsetch|searxng|verifier'
```
En instalación nueva no instalar verifier. En migración respaldar config chmod600 antes de cada cambio, confirmar ausencia de trabajos activos; no borrar entradas históricas hasta asegurar dependencias. Backups actuales /root/.hermes/config.yaml.bak-web-donsetch-20261217-112152 y .bak-verifier-disable-20261217-112222 (mismo prefijo). Rollback autorizado: restaurar config correspondiente, comprobar estado plugins (enable si necesario), reiniciar gateway. No copiar secretos de backup a repo.
Gateway restart PID290782→447090, active 11:23:29 UTC, WS9120, dashboard9119 PID230799 sin reinicio. Tres sesiones unknown_execution bloqueadas por Hermes; no replay ni borrado automático, /discard o /reset solo tras revisar. Warning teardown state.db reabierta, perfil research auth basic ignorado, sin messaging platforms; no afirmar fallo de servicio por estos warnings.
D6 sesión 1368e938, prompt dirigido web_search/web_extract PostgreSQL17 pg_dump: 9.9s CLI, 9.2s gateway, 3 API, 2 tool turns, web_search1.28s 1822chars, web_extract0.74s 13532chars; respuesta -s/--schema-only, URL https://www.postgresql.org/docs/17/app-pgdump.html; sin scripts/skills, sin SearXNG ni verifier observados. PASS funcional dirigido (no prueba de concurrencia ni autonomía general).
D7-D11: plugin usa subprocess.Popen([binary_path,"mcp","--supervised"]); no remote endpoint entre 6 parámetros, no adaptar. CT251 procesos locales PID447694/447701 (~44MiB RSS sumados), BladeBro daemon, Chromium externo CDP 127.0.0.1:9222. No conexión CT259 ni journal actividad observada durante inspección (no captura de red durante llamada); arquitectura local demostrada por proceso y código. Estado DonSeTch good, 42.2MB caché, 14 domain profiles, local keyless, sin proxies; navegador auto, 2 lanes idle300s, harvest auto, seed auto, root /root/.cache/donsetch/browser. Historial render help.sap.com 9/9 content, docs.oracle.com 4/4, se80.co.uk 0/1; no equivale a garantía de acceso.
Unidad Chromium observada completa:
```ini
[Unit]
Description=Chromium CDP browser for DonSeTch
After=network-online.target
Wants=network-online.target
[Service]
Type=simple
User=donsetch-browser
Group=donsetch-browser
Environment=HOME=/var/lib/donsetch-browser
Environment=XDG_RUNTIME_DIR=/run/donsetch-browser
RuntimeDirectory=donsetch-browser
RuntimeDirectoryMode=0700
StateDirectory=donsetch-browser
WorkingDirectory=/var/lib/donsetch-browser
ExecStart=/usr/bin/chromium --headless --disable-dev-shm-usage --no-first-run --no-default-browser-check --remote-debugging-address=127.0.0.1 --remote-debugging-port=9222 --user-data-dir=/var/lib/donsetch-browser/cdp-profile about:blank
Restart=on-failure
RestartSec=5
TimeoutStopSec=30
[Install]
WantedBy=multi-user.target
```
En nuevo CT provisionar usuario/grupo servicio no root, paquete Chromium versión registrada, permisos y unidad /etc/systemd/system/donsetch-chromium.service; systemctl daemon-reload && systemctl enable --now donsetch-chromium.service. Receta reconstruida, no probada desde cero; recuperar configuración CDP efectiva, no copiar cookies/credenciales/caché sin autorización. CDP solo loopback. Verificar donsetch status, browser status, MCP tool smoke y acceso SAP/Oracle según necesidad.
CT251 8GiB RAM 5.5 disponible, 32G raíz 19G disponible al D10; no dimensionamiento final.

## 4. Consolidación candidata, no ejecutada
Mantener plugin local Hermes; OWUI actual server:mcp:donsetch -> CT259 .173:8765. Posible un único binario instalado junto a Hermes, dos procesos nativos: stdio supervisado y HTTP para OWUI. donsetch mcp --http --host HOST --port 8765; endpoint /mcp, DONSETCH_TRANSPORT__TOKEN para Bearer, TIMEOUT_SECS default300, CORS opcional. Proteger bind/firewall/HTTPS y credenciales nuevas; no exponer CDP. No arrancar HTTP adicional ahora. Verificar aislamiento usuario, caché/locks, concurrencia, perfiles, navegador compartido, transport env no heredado incorrectamente por stdio, permisos y recuperación tras restart. Si no compatible conservar instancias separadas. No retirar CT259 hasta inventario de consumidores y smoke OWUI. No declarar 7 LXC ni reducción definitiva hasta decisión final.

## 5. Evidencia y límites de aceptación
Prueba autónoma constante: Necesito recuperar una tabla Oracle 19c eliminada accidentalmente sin retroceder la base de datos de producción. Investiga el procedimiento correcto, verifica la sintaxis exacta e incluye referencias documentales y páginas. No ejecutes ninguna operación sobre bases de datos.
- B6: 386.6s log (~6m28s CLI), no QMD; selección FAIL. Respuesta identifica RMAN RECOVER TABLE, otras imprecisiones.
- B20: 151s, 24 herramientas reportadas, 2 skills, 2 scripts, 52.7K contexto; carga QMD autónoma, recuperación rápida, grounded-citations genera ledger redundante; omite RECOVER TABLE.
- C2: QMD timeout300s sin cargar skill, interrumpida 7m42s; no confundir con nueva sesión C7.
- C7: 127s, 26 herramientas, 2 skills, 1 script (metadata, no ledger), 55.5K contexto; sesión 902d4a18. Carga qmd-retrieval antes de QMD, búsquedas ~0.3–1.6s, get ~0.6–4.7s. Errores de schema query/metadata corregidos; web_extract SearXNG falla y fallback DonSeTch. Respuesta omite RMAN RECOVER TABLE, propone TSPITR sin impacto, gramática Flashback Drop no certificada, páginas no cotejadas con folios originales. No aprobar receta DBA; no operaciones BBDD visibles. Mejora tiempo ~67%, no equivalencia de calidad ni causalidad estadística.
- D6 prueba dirigida PASS; no repetir campaña Oracle como condición de limpieza. Calidad investigación abierta, cobertura alternativas y stop cuando evidencia suficiente pendientes. Mantener reasoning 16K/low y compactación aceptada según documentos vigentes. No reducir presupuesto ni cambiar prompts por caso particular.
- Verificador antiguo v0.4.1 previamente invocaba custom:gptoss-local endpoint obsoleto y fallback a Basalt; disable comprobado, entrada auxiliary.skynet_verifier permanece como rollback, no recrearla en nueva instalación. No inferir que todos los tiempos anteriores fueron causados por verifier.

## 6. Checklist antes de destruir cualquier CT
- [ ] Exportar config.yaml saneado, SOUL/MEMORY/USER y skills reales con hashes; conservar recursos asociados y permisos; no copiar secretos a Git.
- [ ] Exportar receta instalador/pin Hermes y DonSeTch, hashes binario/BladeBro/paquete navegador, configuración CDP/cache efectiva saneada, unidades systemd.
- [ ] Comparar archivo qmd-retrieval archivado con instalado; verificar MEMORY completa y discrepancias previas.
- [ ] Inventariar consumidores CT102/255/256/259/252, incluido OWUI y perfiles Hermes; resolver TEI/QMD end-to-end.
- [ ] Recuperar corpus, índices, modelos, lockfiles, scripts y backups verificados (PBS no demostrado).
- [ ] Validar nueva instalación aislada: gateway/dashboard, QMD léxica/get/citas, web nativa, OWUI, browser, seguridad, arranque, concurrencia, rollback; documentar desviaciones.
- [ ] Autorizar promoción y retirada explícitamente. Ninguna eliminación realizada aquí.
