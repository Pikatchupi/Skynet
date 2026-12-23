# SKYNET — INGESTION-MASTER
Baseline: 2026-12-23. Entrada operativa obligatoria para cualquier agente (Henry, Mirai, otros) y operador. Contrasta los scripts de producción del repositorio con R05/C05/K31/K32; no es una nueva campaña de investigación. El [README de construcción](README.md) conserva la historia e instalación; este documento gobierna la operación de ingesta.

**Entrada única para ejecutar una campaña:** leer completo este master y [INGESTION-EXECUTION.md](INGESTION-EXECUTION.md), anexo operativo obligatorio (contrato, estado/reanudación, comandos por etapa, gates, preparación incremental, GPU, promoción, rollback, pruebas y entrega). No seleccionar snippets históricos ni depender de memoria del chat. El anexo explicita qué recetas parametrizadas aún requieren prueba/operador; no concede permisos ni implica executor autónomo.

## 0. Contrato de ejecución

1. Leer [AGENTS.md](../../../AGENTS.md), [CURRENT_STATE.md](../../../CURRENT_STATE.md), [ROADMAP.md](../../../ROADMAP.md), [ACCESS-POLICY](../../infrastructure/ACCESS-POLICY.md) y este documento. Obtener el HEAD vigente; no ejecutar desde un checkout desactualizado. Consultar las decisiones fechadas pertinentes, no repetir experimentos históricos.
2. Inspeccionar estado real (catálogo, recibos, auditorías, F2, selección, corpus, jobs, QMD e inferencia). Elegir **la primera etapa pendiente de cada fuente**, no empezar desde cero. Un trabajo activo no se inicia de nuevo. Reconciliar evidencia persistente cuando el journal no esté disponible.
3. Distinguir diagnóstico de ejecución: la petición de revisión permite lectura; una campaña con escrituras, parada de Basalt/GPU, promoción o exclusión requiere autorización explícita dentro de la política. Si ya hay autorización para la campaña, no pedirla en cada comprobación rutinaria. No crear credenciales ni elevar permisos por cuenta propia.
4. Usar herramientas nativas instaladas y los scripts versionados. Confirmar sus hashes/versiones con el despliegue. Ante discrepancia o acceso insuficiente, identificar el bloqueo concreto; no sustituir SSH por mecanismos improvisados ni inventar CLI. No usar CT255/259, TEI, índices históricos ni SKYDEV como producción.
5. Conservar originales, resultados, logs, manifestaciones y versión aprobada anterior. Nunca convertir RC0, una comparación heurística o un LLM que responde en evidencia de fidelidad exhaustiva. Registrar resultado por etapa, motivo, identificadores y siguiente acción. No subir documentos privados, logs con contenido, contraseñas ni tokens a Git.

### Mapa mínimo, no dependiente del modelo

| Recurso | Ubicación efectiva |
|---|---|
| Agente | CT274, cuenta de ejecución `hermes`, repo `~/skynet-repo`, acceso `ssh skynet-knowledge` como identidad de infraestructura `henry` |
| Conversión, auditoría, QMD | CT270 `skynet-knowledge`, scripts `/opt/skynet/knowledge`, Python `/opt/skynet/mineru/bin/python` |
| Datos CT270 | `/var/lib/skynet/knowledge` (en adelante ROOT), `intake/catalog.json`, `conversions/<sha>/`, `audits/`, `postprocess/<sha>/`, `qmd/` |
| NAS | prxovi1 exporta `/srv/skynet-library`, prxsky1 monta `/mnt/skynet-library`, CT270 recibe `/srv/skynet/library` NFS. Subdirectorios `Entrada/`, `Biblioteca/` |
| Origen | `destination` del catálogo es **relativo a Biblioteca**; `staging` es ruta local absoluta. Comprobar SHA256 de ambos contra clave del catálogo. |
| Inferencia | CT272, `skynet-inference.service`, `http://skynet-inference.pika.com.es:8134/v1`, modelo qwen4-base. |
| QMD | usuario `skynet-qmd`, QMD 2.9.0, Node 24.24.0, `/etc/skynet/knowledge/qmd.env`, MCP `http://skynet-knowledge.pika.com.es:8181/mcp`. |
| GPU | prxsky1, RTX4060Ti 16GB, lock de ventana F1 `/run/lock/skynet-knowledge-gpu.lock`. Basalt normalmente posee la GPU. |

Usar DNS/aliases configurados, no IP históricas. Las lecturas de artefactos CT270 y de cuatro originales NAS están verificadas (MAP03); no implican acceso de escritura ni lectura exhaustiva de todas las fuentes. El mecanismo privilegiado delegado aún no se ha aprobado/desplegado. La cuenta `henry` puede hacer revisión remota; para los comandos de administración que se muestran abajo se requiere operador autorizado o mecanismo futuro equivalente. Ver [mapa agente](../agent/OPERATIONAL-MAP.md). QMD MCP es búsqueda, no administración.

## 1. Recepción e inventario

Herramienta [intake.py](intake.py). Solo PDF en esta ruta; otros formatos requieren procedimiento independiente. No aplicar si hay transferencias en curso o NFS no montado. Desde CT270, cuenta operativa autorizada:

```bash
cd /opt/skynet/knowledge
PY=/opt/skynet/mineru/bin/python
"$PY" intake.py scan
"$PY" intake.py plan /ruta/al/manifiesto.tsv
# Solo tras confirmar plan y autorización de archivo:
"$PY" intake.py apply /ruta/al/manifiesto.tsv
```

TSV con cabecera `source<TAB>sha256<TAB>destination<TAB>evidence`. Origen relativo a Entrada; destino canónico `producto/version/producto_version_documento_edicion.pdf` o `producto/producto_documento_edicion.pdf` cuando versión desconocida. Identificación por portada, edición/part number y evidencia, no solo nombre. Misma huella → un destino; nombres distintos no demuestran contenido distinto. Conflictos → revisión; nunca sobrescribir. Apply hace staging verificado, hardlink en NAS, verifica hashes, guarda catálogo atómico antes de retirar el nombre de Entrada. Reanudar con mismo plan si se interrumpió. `scan` y `plan` no alteran originales, pero el script toma lock local y puede crear su directorio de trabajo: para revisión estricta usar catálogo/evidencia de solo lectura.
Exclusión `intake.py exclude <sha> --reason <motivo>` elimina los nombres NAS/staging del original no convertido y deja tombstone; **acción destructiva excepcional y autorización específica**, no método normal de cuarentena. Ejemplo histórico: E54759 6p. No usar para corregir un informe F2.

## 2. F1 — conversión MinerU

[convert.py](convert.py) y [gpu-batch.sh](gpu-batch.sh) son la implementación. Pins: MinerU 4.4.6, DocVortex 0.8.9, ONNXRuntime 1.32.0, Pillow 13.0.0. Config `/etc/skynet/knowledge/mineru-config.yaml`, Advanced, OCR txt, pages all, ZIP, WebGPU real. No actualizar dependencias ni parchear prompts/código durante campaña.

Plan en CT270, antes de reservar GPU:
```bash
/opt/skynet/mineru/bin/python /opt/skynet/knowledge/convert.py --plan NOMBRE_CANONICO.pdf
# Alternativa campaña de pendientes (deadline ISO8601 con offset real):
# .../convert.py --plan --nightly --deadline 'YYYY-MM-DDTHH:MM:SS+01:00'
```
Ejecutar el **wrapper host** [gpu-batch.sh](gpu-batch.sh) (copia desplegada verificada, prxsky1, CT270/272 correctos) pasando los mismos nombres o `--nightly --deadline <fecha>`. Usar systemd-run con nombre único para lotes largos; no envolver directamente convert.py en un job GPU fuera del control host. El wrapper verifica plan, no para Basalt si PENDING_DOCS=0, toma lock, health loaded:true, verifica dispositivos/Vulkan, para inferencia, espera VRAM <=1024 MiB, ejecuta y restaura Basalt en salida/TERM/INT. **Advertencia:** el wrapper F1 existente puede detener CT270 si la GPU no se libera; confirmar que no hay trabajos ajenos y que esa contingencia forma parte de la autorización; no reutilizarlo para embeddings.
Nightly: mayor a menor, corte blando (no comenzar después del plazo, últimas dos horas excluye >1000p, última hora >500p, estimador 3s/p+120s). Un reintento solo para salidas nativas -6/-11/134/139 tras comprobar GPU; dos fallos nativos consecutivos en distintos documentos o fallo sistémico → parar; guardar review.json. Otros RC no se fuerzan. Revisar log, receipt/review y Basalt restaurado incluso ante RC no cero. No aceptar ZIP huérfano sin recibo.

Recibo ROOT/conversions/SHA/receipt.json: source_sha256, destination, pages, artifact, zip_sha256, config_sha256 y versiones. Gate: origen SHA, ZIP CRC, markdown.md no vacío, middle_json páginas/full-document y roundtrip, structured_content legible, layout WebGPU efectivo. Si recibo/config/versiones/ZIP ya íntegros, el script omite conversión; si difieren, detiene, no sobrescribe. El estado `archived_pending_conversion` del catálogo **no** determina si falta F1. No borrar staging ni ZIPs.

## 3. Auditoría F1

[audit.py](audit.py) prepara la campaña desde recibos; [audit-volume.py](audit-volume.py) genera evidencia. No necesita otra conversión ni reserva de GPU. Ejecutar solo documentos que no tienen auditoría válida para el ZIP exacto:
```bash
/opt/skynet/mineru/bin/python -u /opt/skynet/knowledge/audit.py NOMBRE_CANONICO.pdf
```
Admite varios nombres canónicos distintos; no `--help` ni un directorio para audit.py. Cada campaign-* tiene latest-audit apuntando a audit-* y enlaces a ZIP/origen/log. Consultar 01-campaign.json, 02-summary.json, 03-pages.json, 04-identifiers.json, 05-table-candidates.json, 06-page-evidence.json, 07-warnings.json, 08-audit-errors.json y 09-summary.tsv. Verificar identidad y cobertura, errores vacíos, número de summaries, zip_ok/middle_coverage_ok/structured_coverage_ok/full_document. `AUDIT_EXECUTION_OK` significa ejecución estructural correcta, no admisión. Diferencias de identificadores, páginas o tablas son señales: contrastar con pdftotext -layout y páginas originales, no aplicar porcentaje universal ni repetir auditoría sin causa. Preservar informes.

## 4. F2 — posproceso nativo

[postprocess.py](postprocess.py) recibe **ruta del directorio audit-*** real bajo ROOT/audits, no PDF, nombre ni --help. [postprocess_doc.py](postprocess_doc.py) usa MiddleJson y LLMAidedConfig: primero cross_page_table_cell_merge sin titles, después title_leveling sin merge, en el mismo objeto; thinking=false, concurrency=1, temperaturas nativas. JSON con skip_defaults=True; no introducir el patch experimental de títulos ni usar antiguo C05B JSON no recargable.

```bash
# En CT270, Basalt activo y modelo comprobado:
curl -fsS --max-time 10 http://skynet-inference.pika.com.es:8134/v1/models
export SKYNET_LLM_BASE_URL=http://skynet-inference.pika.com.es:8134/v1
export SKYNET_LLM_MODEL=qwen4-base
# SKYNET_LLM_API_KEY: usar configuración local aprobada;
# en la instalación LAN sin API key se utilizó el valor convencional "local".
# Nunca enviar documentos a un endpoint remoto ni imprimir secretos.
: "${SKYNET_LLM_API_KEY:?Configurar autenticación local aprobada antes de continuar}"
/opt/skynet/mineru/bin/python -u /opt/skynet/knowledge/postprocess.py "$AUDIT"
```

AUDIT se fija previamente a la ruta comprobada, no se toma la última por fecha sin validar identidad. No ejecutar toda una auditoría histórica si contiene documentos ya procesados. El driver crea intento nuevo por cada summary, no omite F2 válido; seleccionar pendientes antes de invocar (campaña acotada o selección de evidencia que preserve enlaces al ZIP exacto). No copiar/alterar el informe fuente para simular éxito. La orquestación general de selección/reanudación F2 todavía requiere consolidación; para una campaña nueva con todos sus docs pendientes se usa directamente el driver. F2 puede convivir con consultas CPU; **no** con F1/embedding GPU que detenga Basalt. Ejecutar trabajos largos bajo systemd-run autorizado, conservar IDs y logs. No repetir un REVIEW por defecto.

Cada attempt: baseline.md, merged.md/json, enhanced.md/json, report.json, assessment.json, postprocess.log. Comprobar repetición del SHA de ZIP y staging, page count, baseline_matches_zip_md, cells_reload_ok, roundtrip_ok, source_unchanged, only_heading_levels_changed y contadores merge/titles. assessment postprocessed_pending_review con hashes enhanced válidos = F2 objetivo OK; assessment review conserva evidencia. RC1 global puede ser un documento REVIEW, no significa que todo falló. Un intento sin assessment o incoherente es error/incompleto, nunca admitir. No elegir simplemente el intento más reciente; conservar el aprobado.

## 5. Fidelidad y selección de artefactos

| Caso | Decisión |
|---|---|
| F1 o auditoría inconsistente | No indexar; conservar y aislar. |
| F2 OK y comprobaciones objetivas válidas | enhanced.md + enhanced.json candidatos; revisar semántica y registrar admisión. |
| Solo fallo de títulos | merged.md + merged.json (cells-only), tras verificar texto, render exacto, páginas, hashes y jumps de tabla pertinentes. |
| Fallo de merge | baseline F1 para evaluación aislada o cuarentena; examinar límites concretos contra original. Solo aceptar merged/enhanced si evidencia y aprobación justifican que las filas/celdas no se han perdido o fusionado incorrectamente. |
| Defecto material en PDF convertido | Cuarentena; buscar HTML oficial equivalente primero; si no es suficiente, una prueba alternativa acotada de conversor existente, luego reparación individual justificada si procede. Nunca inventar texto faltante. |
| HTML oficial ya aprobado | No volver a convertir ni admitir Markdown PDF rechazado. Validar espejo y preservar URL+ancla. |

Para cada fuente: registrar SHA completo, edición, ZIP/attempt, stage, SHA de Markdown y JSON (o miembros ZIP/HTML), páginas/URL, pruebas, fallos residuales, decisión y motivo, fecha/autoridad. No alterar report.json/assessment.json para reflejar aprobación humana. Extraer de log solo las operaciones fallidas y de PDF las páginas afectadas; no cargar manuales gigantes al contexto. Revisión dirigida no es garantía exhaustiva. No reabrir las aprobaciones fechadas sin nueva evidencia. Consultar [FIDELITY-REVIEW-20261223](FIDELITY-REVIEW-20261223.md).

### HTML R04/R05
[Manifest](../../../research/MANIFEST-html-corpus-20261216.md), [procedimiento](../../../research/SKY-KNOWLEDGE01-INGESTION-PROCEDURE-R05-20261216.md) y espejo Git `html-corpus/mirror-20261216/`; validar SHA256SUMS-mirror-20261216.txt desde su base correcta. SOA WLST E96877-03 y Data Guard 11.2 E41134-03 son los dos libros aprobados vía HTML (95 ficheros, 41 contenido/54 assets; TOC 6/6 + 33/33; anclas 614/614 + 400/400; controles de defectos 8/8). No descargar de nuevo las mismas ediciones si espejo íntegro. Solo contenido, no CSS/JS/nav, con URL canónica y anclaje real; jamás inventar página PDF para HTML. **Admisión e indexación HTML R05 validadas en campaña inicial** mediante [prepare-html-r05.py](prepare-html-r05.py), preservar URL/ancla/hash y selección. No sustituir por PDF.

## 6. Preparación corpus y QMD lexical

[prepare-qmd.py](prepare-qmd.py) genera **nuevo** ROOT/qmd/pilot-* a partir de intentos explícitos, no actualiza existente. Invocación:
```bash
/opt/skynet/mineru/bin/python -u /opt/skynet/knowledge/prepare-qmd.py "$NEW_PILOT" "${ATTEMPTS[@]}"
# --review-fallbacks antes de NEW_PILOT: permite REVIEW con reglas conservadoras
# para corpus aislado, no aprobación automática.
```
NEW_PILOT debe ser nuevo y bajo ROOT/qmd; ATTEMPTS son directorios reales, uno por SHA. Selección validada por recibos/assessment/MD/JSON; en fallback comprueba ZIP, controles F2, inventario de páginas y native render. Grupos por paragraph_title, render nativo, reconstrucción EXACT respecto elegido, ID por prefijo SHA+ordinal, metadata producto/versión/origen/SHA/section/pdf_index_start,end (físico base0; mostrar al usuario +1, no folio impreso). Bundles <=500 y <8MiB, processor.mjs JSON version1; no indexar Markdown gigante plano, no cortar por páginas arbitrarias. config/index.yml, manifest.json, selection.json con --review-fallbacks. No renombrar claves sin razón.
[qmd-review-20261223.sh](qmd-review-20261223.sh) es **evidencia de campaña concreta**, exige 25/42 documentos y counts fijos, construye piloto nuevo y arranca embedding CPU; **no relanzar para ampliar el corpus, ni usarlo como automatización general**. El script actual no sabe aplicar las cuatro excepciones aprobadas ni HTML en índice existente. Pendiente adaptador/orquestación mínima (no motor nuevo); usar sección 8 para pruebas.

Para indexación nativa de un piloto ya preparado, ejecutar como skynet-qmd con permisos adecuados (ver patrón exacto del script anterior); nunca editar SQLite manualmente. Cargar entorno persistente y sobreescribir exclusivamente rutas del candidato:
```bash
set -a
. /etc/skynet/knowledge/qmd.env
set +a
export INDEX_PATH="$OUT/index.sqlite" QMD_CONFIG_DIR="$OUT/config" XDG_CONFIG_HOME="$OUT/config"
export QMD_FORCE_CPU=1 QMD_EMBED_PARALLELISM=2
unset QMD_LLAMA_GPU
cd "$OUT"
qmd() { runuser -u skynet-qmd -- /usr/local/bin/node /opt/skynet/qmd/app/node_modules/@tobilu/qmd/dist/cli/qmd.js "$@"; }
qmd status
# Cuando las fuentes del candidato se hayan actualizado y validado:
qmd update
qmd status
```
OUT se fija y comprueba como piloto autorizado, con rutas accesibles al usuario de servicio, no raíz QMD productiva. Conserva rutas de modelos/cache del entorno, verifica que config/index.yml corresponde a OUT. No ejecutar update si no cambió corpus. Comprobar integridad exactamente como [qmd-review-20261223.sh](qmd-review-20261223.sh): mapear claves únicas del manifest a colección y SHA256(body.strip()); SQLite solo lectura, SELECT d.path,d.collection,c.doc FROM documents d JOIN content c ON c.hash=d.hash WHERE d.active=1; basename de path; igualdad completa y PRAGMA quick_check=ok. Distinguir archivos, chunks, fuentes y vectores. Preservar metadatos/URL/anclas. Para modificación incremental guardar copia consistente del índice (SQLite backup API o snapshot consistente, sin escritor; no copiar solo DB con WAL activo), config, fuentes y manifest. No alterar el índice servido. Actualizaciones nativas deben conservar hashes/vectores de registros sin cambios; verificar antes/después, sin `embed -f`.

## 7. Embedding GPU — receta K31 (no repetir benchmark)

QMD nativo: EmbeddingGemma-300M-Q8_0 GGUF (hash b5ce9d77a3fc4b3b39ccb5643c36777911cc4eb46a66962eadfa3f5f60490d63); reranker Qwen3 0.6B Q8_0, expansión QMD 1.7B Q4_K_M según qmd.env. K31 GPU Vulkan P1 validado sobre 77 registros, incremental 77→78 preservó vectores anteriores; campaña inicial completa posterior verificada en [cierre KNOWLEDGE09](ACCEPTANCE-20261223.md); no utilizar K30-D TEI/BGE-M3. CT270 enumeración Vulkan RTX4060Ti como skynet-qmd verificada. Fuente [checkpoint K31/K32](../../../research/SKY-KNOWLEDGE01-INGESTION-CHECKPOINT-20261216.md) y [README](README.md).

1. Si no hay pending, no detener Basalt. Verificar que no queda escritor CPU ni otro trabajo GPU, identidad y hashes modelo/config/índice, hacer copia consistente. Una sola ventana autorizada con el lock compartido F1 y restauración en salida normal/errores/señales. La receta/wrapper de campaña [qmd-embed-k31-20261223.sh](qmd-embed-k31-20261223.sh) completó embeddings y restauró Basalt; gate final corregido tras RC255 y validado manualmente. Generalización y validación autónoma pendientes; ejecutar bajo operador, no dejar GPU parada indefinidamente.
2. En prxsky1 comprobar Basalt loaded=true, Vulkan en CT270 como usuario real, estado GPU. Parar **solo** `skynet-inference.service` de CT272 dentro de ventana autorizada; esperar VRAM <=1024 MiB y comprobar procesos. No parar CT270 completo ni tocar SKYDEV. Si no se libera, abortar, resolver proceso identificado y restaurar inferencia con seguridad.
3. Con las variables de OUT del apartado 6, en CT270 y mismo usuario/modelo/índice:
```bash
unset QMD_FORCE_CPU
export QMD_LLAMA_GPU=vulkan QMD_EMBED_PARALLELISM=1
export VK_DRIVER_FILES=/usr/share/vulkan/icd.d/nvidia_icd.json
qmd embed --timeout 120
qmd status
```
4. Capturar inicio/fin, progreso native status y nvidia-smi, confirmar uso real GPU; Vulkan enumerado no demuestra offload y QMD puede hacer fallback silencioso a CPU (buscar warning). Si fallback, no continuar 40h a ciegas: parar job, conservar vectores y diagnosticar; no reindexar ni cambiar modelo. Timeout no equivale a completado: comprobar estado posterior y reanudar solo pendientes. No afirmar factor de aceleración hasta medir corpus actual.
5. Al finalizar/parar, liberar GPU y restaurar Basalt, health loaded:true y modelo qwen4-base /v1/models, comprobar proceso GPU. Si no recupera, incidencia explícita; no modificar servicios no autorizados. Para búsqueda normal volver a CPU P2 (QMD_FORCE_CPU=1, QMD_EMBED_PARALLELISM=2, QMD_LLAMA_GPU ausente), no activar GPU en MCP permanente. No editar qmd.env productivo para una campaña.

## 8. Aceptación y entrega

- Gate lexical de apartado 6 completo tras selección final e HTML. Cobertura de todas las fuentes admitidas, ninguna cuarentena mezclada. Native status sin pendientes (si salida muestra Pending: 0 verificar numéricamente), vectores no nulos, SQLite quick_check, persistencia, ausencia de regresión de vectores intactos. Registrar conteos/tiempos y estados por fuente.
- Reutilizar controles históricos AUDIT01/K31/K32, no otra campaña comparativa: Oracle V$ROLLSTAT/UNDOSTAT/PARAMETER, PostgreSQL pg_stat_activity, códigos de error exactos, tablas con continuidad, filtros de versión, consulta sin evidencia y controles SOA/DG del manifest HTML. Verificar contenido real de get/multi_get y cita/versión, no solo snippet. Probar pregunta natural desde Henry y UI en sesión normal, incluyendo evidencia no encontrada; no dar por hecho integración si solo se inicializó MCP.
- Búsqueda: lex-first tipada searches:[{type:lex,query:...}], colección producto/versión, rerank:false y pocos candidatos. Escalar vec/hyde y rerank solo si insuficiente; query string por defecto activa expansión/rerank. No cambiar modelos/embeddings para recuperar documentos que ya están.
- Mantener producción y candidato separados. Preparar promoción documentada con índice/config/fuentes coherentes (sus rutas absolutas deben existir), copia de versión anterior y rollback; aprobación del operador, verificar servicio/config efectivo, consulta, reinicio controlado en mismo entorno y clientes. Si falla, volver a versión previa y verificar. Receta manual y rollback probados [KNOWLEDGE09](ACCEPTANCE-20261223.md): copiar env/config y SQLite backup API, cambiar solo tres rutas, reiniciar solo skynet-qmd-mcp.service, esperar listener del MainPID antes de leer entorno como usuario de servicio, MCP query/get; rollback env previo y reiniciar/esperar/verificar. No hay promoción general automatizada validada todavía; no apuntar servicio productivo al piloto REVIEW sin aceptación. Nunca expongas QMD por WAN: QMD_ALLOWED_HOSTS es validación Host, no autenticación ni ACL IP; para datos privados revisar autorización segregada antes de incorporarlos.
- Cierre por campaña: fuente/SHA, etapa, artefacto seleccionado y hashes, evidencia, admisión/cuarentena, resultados índice, versiones, tiempos, dependencias, restauración Basalt, backup/rollback y pendientes. Actualizar CURRENT_STATE/ROADMAP y documentos afectados. Una cuarentena declarada no bloquea la admisión del resto; no llamarla 100% sin explicar excepción.

## 9. Checkpoint de campaña inicial (evidencia 23/12, NO estado vivo)

| Gate | Último resultado observado |
|---|---|
| Catálogo | 46 fuentes únicas, incluida Solaris intro excluida y MariaDB en review F1 |
| F1 y auditoría | 44 conversiones, 44 auditorías estructurales PASS; preservar recibos |
| F2 | 44 informes; 25 OK / 19 REVIEW (15 títulos, 4 merge); 5 límites merge revisados por Henry MAP03 |
| Selección | [Aprobación](FIDELITY-REVIEW-20261223.md): 4 fallos merge con filas independientes; PG15.20 merged, Oracle12.2 Reference/Solaris10 Basic/Oracle12.2 Backup Reference enhanced. Otros 15 títulos merged. No reejecutar F2. |
| Piloto 1 | pilot-20261223-063822: 25 PDFs, 29.871 registros |
| Piloto grande | pilot-review-20261223-065616: 42 PDFs, 23 enhanced/15 merged/4 baseline; 121.468 registros exactos. CPU embed llegó al menos a 3536 vectores; estado posterior debe verificarse. |
| Selección deseada | 42 PDF: 26 enhanced/16 merged/0 baseline; más 2 HTML oficiales. 4 reemplazos y adición de 2 HTML, no reconstrucción indiscriminada. |
| Corpus final productivo | [Cierre KNOWLEDGE09](ACCEPTANCE-20261223.md): pilot-approved-20261223-092158, 44 admitidos (42 PDF 26 enhanced/16 merged + 2 HTML 1022 registros), 122490 activos, 122457 hashes completos, 140267 vectores, 6608 preservados binariamente, 0 pendientes. Basalt restaurado. Promoción y rollback probados; Henry/UI PASS funcional, eficiencia REVIEW. |

El piloto grande histórico no equivale al corpus definitivo ahora promovido; no ejecutar el script 42-docs otra vez ni borrar vectores calculados. En caso de CPU activo comprobar/coordinar su parada; si otro job GPU en marcha, monitorizar en vez de lanzar otro. Confirmar estado actual antes de decidir orden de update/embed; no competir por la GPU ni repetir conversiones. La revisión de MariaDB queda aislada; Solaris excluida no se recupera sin nueva decisión.

## 10. INGESTION-AUTO01 — cierre de automatización tras campaña inicial

Orden acordado 23/12: documentación integral congelada ahora en master + anexo; revisar disciplina/eficiencia de Henry y UI antes de prueba autónoma y de consolidar skill/executor. No ejecutar nuevas campañas ni cambiar runtime por esta actualización. El procedimiento manual completo queda disponible para agentes tras esa revisión.

La receta nativa existe y gran parte de las etapas está validada individualmente. **Todavía no existe ni se ha probado un único ejecutor autónomo end-to-end.** No confundir documentación creada con ejecución aceptada. Trabajo mínimo restante:
- Un manifest de admisión por SHA/artefacto (decisión explícita, no alterar assessments) y planificador idempotente por etapa, con selección de pendientes F2 sin reprocesar.
- Generalizar preparación de corpus para aplicar selección autorizada e incorporación HTML con procedencia; reutilizar adaptación R05 y actualización incremental validadas, verificar los vectores existentes. Usar API/CLI nativas; no nuevo conversor.
- Orquestación de GPU para embeddings conforme K31, ventana/lock/preflight/stop controlado/restore/health. Validarla en entorno aprobado; no reutilizar sin cambios la contingencia de apagar CT270 del wrapper F1.
- Procedimiento probado de promoción/rollback, registro de estado e informe. Mecanismo operativo autorizado y acotado para los agentes según ACCESS-POLICY; no sudo ilimitado.
- Prueba de aceptación desde sesión nueva de Henry/Mirai usando solo la orden de ingesta y este repo: un PDF nuevo representativo y otra ejecución idéntica (no reprocesa ni para GPU); un caso de REVIEW y una recuperación de trabajo interrumpido; evidencia, permisos, rollback y recuperación QMD. Validar sin enseñar al agente comandos uno a uno. Cerrar solo si se verifica resultado real; no repetir la investigación que produjo R05/C05/K31. Campaña inicial cerrada (ver §9); preservar el corpus productivo.

Referencias históricas para dudas específicas: [R05](../../../research/SKY-KNOWLEDGE01-INGESTION-PROCEDURE-R05-20261216.md), [C05](../../../research/SKY-KNOWLEDGE01-C05-POSTPROCESS-CLOSE-RUNBOOK-20261216.md), [K31/K32](../../../research/SKY-KNOWLEDGE01-INGESTION-CHECKPOINT-20261216.md), [AUDIT01](../../../research/SKY-KNOWLEDGE01-AUDIT01-20261216.md), [QMD retrieval](../../../research/artifacts/hermes-efficiency01/qmd-retrieval/SKILL.md). Las rutas de laboratorio de esas fuentes son historia, no comandos actuales.
