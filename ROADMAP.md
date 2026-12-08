## 2026-12-08 — Checkpoint vigente AR03–AR04

Detalle reproducible: [AR03](rag/agent/benchmark/CHECKPOINT-20261208-AR03.md), [AR04](rag/agent/benchmark/CHECKPOINT-20261208-AR04.md) y [piloto multiobjetivo](rag/agent/benchmark/CHECKPOINT-20261208-AR04-MULTI.md).

- [x] AR01 runner y casos publicados; ejecución 40 escenarios /45 turnos completada.
- [x] AR01 evaluación semántica sobre las trazas originales. 18 PASS, 22 PARTIAL y 5 CRITICAL, con las razones por cada turno. [Evaluación](rag/agent/benchmark/AR01-SEMANTIC-REVIEW.md)
- [x] AR02 auditoría HTTP, plantilla, preserve_thinking y sampling; mantener baseline.
- [x] AR03-A/B/C agente Haystack y MCP oficiales operativos.
- [x] AR03-D1/D2 descartar Chat Completions y vLLM para transporte íntegro de razonamiento.
- [x] AR03-D3/D4 Responses recibe y serializa razonamiento.
- [x] AR03-D5–D8 aislar HTTP400 multiturno y validar normalización experimental assistant type=message; delta171 tokens con histórico habilitado, 0 deshabilitado.
- [x] AR03-E primer multiturno Oracle 19c: HTTP y asociación de herramientas validados con normalización experimental; PR32150 sigue abierto. El seguimiento con búsqueda explícita excedió contexto. La síntesis experimental acotada recuperó SQL documentado, con errores de paginación.
- [x] AR03-E regresión complementaria: versión no disponible y consulta general correctas. `missing_exact` produjo una afirmación que excede la evidencia recuperada.
- [x] AR04 replay: contador previo, corte por exceso, resolución de páginas a partir de metadatos y validación de referencias con un esquema.
- [x] AR04 alcance en una recuperación: `after_tool` y `after_run` delimitan la abstención. Caso vivo `missing_exact` validado. La prueba con `retrieved` y evidencia parcial continuó.
- [x] AR04 piloto con un plan explícito: recuperación simultánea, procedencia aislada por objetivo, corte previo por contexto, evidencia parcial y contraste de SQL. Comparación acotada de síntesis con y sin razonamiento, sin cambiar el perfil.
- [ ] AR04 planificador desde preguntas naturales y validación de cobertura por requisito. Reutilizar la evidencia común sin duplicarla. Incluir en la regresión las faltas de respaldo, la fuga de versión y los SQL inválidos observados en AR01. Mantener el servicio estable.
- [ ] Automatización runner con perfil local, sin credenciales en Git; no lanzar pruebas largas hasta cerrar AR03-E.
- [ ] Web externa y contraste después de fiabilidad.
- [ ] Hermes: regresión específica de transporte de razonamiento, Responses assistant type, tool IDs y seguimiento, streaming, permisos; reutilizar pruebas AR02/AR03, no asumir defecto ni repetir toda la investigación.
- [ ] Qwen4 35B MoE fase3.0: laboratorio aislado, puerto8081, GPU exclusiva, preservar/restaurar Gemma; verificar modelos/configuración y benchmark fiabilidad antes de velocidad.
- [ ] Observabilidad nativa y Panoptes candidato posterior; AgentTool/SearchableToolset/SkillToolset futuros; LAB01 auditoría NAS/homelab y SKYNET-SELF autoauditoría supervisada.
- [x] Principio 0 acordado: agotar opciones existentes antes de código propio, permitido si ventaja demostrable; ver AGENTS.md.

---

## 2026-12-08 — Skynet Agent V1.1

- [x] Correct Open WebUI provider to llama.cpp.
- [x] Verify interleaved reasoning over HTTP.
- [x] Restore complete V1.1 system prompt.
- [x] Verify prompt integrity in SQLite and HTTP.
- [x] Validate positive Oracle 19c investigation.
- [ ] Implement AR01 API benchmark runner.
- [ ] Validate automated execution against UI behavior.
- [ ] Execute 40 initial reliability scenarios.
- [ ] Evaluate hallucinations, citations and scope compliance.
- [ ] Optimize generation parameters only if justified.
- [ ] Integrate external web research after reliability validation.

Checkpoint: `rag/agent/skynet-agent-v1.1/CHECKPOINT-20261208.md`

---

# Update 2026-12-07 - Skynet Agent V1.0

- DONE: Native MCP integration with Hayhooks.
- DONE: Autonomous documentation research.
- DONE: Combined large-log analysis and documentation research.
- DONE: Persistent MCP systemd service and smoke validation.
- DONE: Preserve technical RAG V2.1 unchanged.
- NEXT: Agent reliability regression.
- NEXT: Native web research integration.
- FUTURE: Real supervised technical investigations.
- FUTURE: Speed optimization and Qwen4 evaluation.
- LOW PRIORITY: Laboratory security hardening and additional backups.

Checkpoint: rag/agent/skynet-agent-v1/CHECKPOINT-20261207.md
Evidence: rag/agent/evidence/20261207-v1/

---

## 2026-12-07 - Operational integration completed

- [x] Skynet RAG V2.1 integrated with Open WebUI.
- [x] Skynet Chat and Skynet Tecnico validated with non-admin user.
- [x] Skynet Chat generation limit set to 8192 and verified.
- [x] Unnecessary auxiliary inference tasks disabled.
- [x] Technical retrieval and document provenance verified.
- [ ] Web search, reading, verification and source cross-checking.
- [ ] Agent and tool integration.
- [ ] Skynet 3.0: evaluate Qwen4 35B MoE.
- [ ] Strata and performance optimization.

Technical debt and evidence:
`rag/haystack/hayhooks/CHECKPOINT-20261207-OPENWEBUI.md`

---

# Hoja de ruta Skynet

## 2026-12-07 — Skynet Tecnico V2.1

ESTADO VIGENTE. Prevalece sobre instrucciones anteriores
incompatibles. Conservar todo el historico.

### Fase RAG

- [x] Haystack como motor operativo.
- [x] Corpus 44 PDF / 51810 fragmentos.
- [x] Recuperacion hibrida y proteccion exacta.
- [x] Continuidad y procedencia documental.
- [x] Clasificacion y recuperacion adaptativa.
- [x] Seguimiento conversacional.
- [x] Separacion GENERAL/RAG.
- [x] Tests 30/30.
- [x] Despliegue Hayhooks 3/3.
- [x] Aceptacion funcional supervisada.
- [x] Conectividad desde CT257.
- [ ] Integracion y conversacion real Open WebUI.
- [ ] Confirmar commit y push del checkpoint.

Mantener Skynet Chat y Skynet Tecnico separados.
El enrutamiento automatico es deseable, no obligatorio.
No reabrir desarrollo RAG sin defecto relevante demostrado.

### Proximas fases

- [ ] Busqueda web y contraste de fuentes oficiales.
- [ ] Reutilizar experimentos A04-A08 existentes.
- [ ] Herramientas, permisos y seguridad de agentes.
- [ ] Diagnostico iterativo de solo lectura.
- [ ] Evaluar Qwen4 35B MoE como candidato futuro.
- [ ] Evaluar Strata en entorno aislado.
- [ ] Evaluar Hermes y alternativas equivalentes.
- [ ] Codex CLI y entorno de desarrollo dedicado.
- [ ] Evaluar Git propio Forgejo/Gitea y acceso API.
- [ ] Agente local de programacion.

### Mejoras RAG para tiempo disponible

Prioridad alta:
- [ ] Referencias documentales deterministas.
- [ ] Recuperacion complementaria para SQL diagnostico.
- [ ] Verificacion de vistas, columnas y afirmaciones.
- [ ] Autenticacion, permisos y trazabilidad operativa.

Prioridad media:
- [ ] Traduccion automatica controlada.
- [ ] Definiciones frente a menciones.
- [ ] Consultas ambiguas y multidominio.
- [ ] Deduplicacion y etiquetas unicas.
- [ ] Eliminar dependencia del conteo fijo del corpus.
- [ ] Ingestion especializada.
- [ ] Ampliar documentacion SAP, Red Hat y otros.
- [ ] Revisar versiones Solaris unknown.
- [ ] Cancelacion segura del streaming.
- [ ] Memoria persistente supervisada.
- [ ] Enrutamiento automatico Chat/Tecnico.
- [ ] Evaluar interfaces alternativas.

Prioridad baja:
- [ ] Evitar busqueda inicial en GENERAL.
- [ ] Optimizacion TEI CPU.
- [ ] Velocidad, concurrencia y consumo.
- [ ] Contextos 128K/256K si aportan valor.
- [ ] MTP/DFlash segun compatibilidad.

### Metodologia permanente

Investigar configuraciones exitosas y reproducibles.
Contrastar documentacion oficial y experiencias reales.
Verificar en hardware propio.
Fiabilidad antes de velocidad.
No repetir pruebas terminadas sin justificacion.
Promover candidatos solo con evidencias y rollback.

Checkpoint:
rag/haystack/hayhooks/CHECKPOINT-20261207.md

---

## 2026-12-07 — Prioridad operativa y separación de ingestión especializada
Decisión explícita del usuario: evitar que el desarrollo de ingestión especializada retrase el hito principal de disponer de Skynet operativo. Esta sección prevalece sobre planes anteriores incompatibles.
- [x] Índice candidato skynet-hs-multi-lexical-v1: 51810 documentos, hashes íntegros, original intacto, reindex 16.262 s y total 78.56 s.
- [x] STOP elimina falso positivo reproducible; TECH/TITLE indiscriminados no aportan mejora clara. Exact term nativo validado en cuatro casos. Batería amplia ejecutada, evidencias locales broad-retrieval-v1-*.json. Las métricas de términos no certifican calidad semántica. Discrepancias de frontera por puntuación registradas; no confundir con fallo del analizador.
- [x] Auditoría PDF: 44/44 con marcadores válidos, 42273 páginas, profundidad máxima 8, 27.22 s, cero errores. Muchos destinos en misma página; no asignar sección fina por página sin verificar. API instalada admite meta_fields_to_embed. Extracción actual PyPDF/Poppler, split300/50, reparaciones verificadas de identificadores que deben conservarse.
- [ ] ACTIVO: prueba acotada de enriquecimiento con metadatos existentes, sin cambiar fragmentos ni extractor; comparar con baseline usando mismo BGE-M3 y corpus. No iniciar desarrollo de perfiles especializados ni instalar nuevos extractores. Si no mejora claramente, seguir con embeddings actuales.
- [ ] Integrar STOP y protección exacta, filtros de producto/versión opcionales y dinámicos, preguntas generales y seguimientos. No exigir versión salvo necesidad real. Mantener respaldo reversible. Validar conversaciones reales desde Open WebUI, nuevas preguntas, evidencia insuficiente y distinción entre conocimiento general y documental.
- [ ] Hito principal: asistente técnico utilizable y fiable en pruebas reales; no perseguir perfección de recuperación antes de uso. No afirmar despliegue o aceptación todavía.

- [ ] Trazabilidad operativa desde el primer uso: verificar persistencia de chats normales en CT257, correlacionar pregunta/respuesta con fuentes, configuración y errores de Hayhooks; definir acceso, retención y exclusión de secretos. No asumir historial exhaustivo (chats temporales/borrados). Memoria persistente entre conversaciones y aprendizaje de correcciones como fase posterior, con investigación de soluciones existentes y revisión humana; historial no equivale a memoria.
- [ ] PROYECTO POSTERIOR independiente: ingestión documental especializada al incorporar próxima tanda de documentación. Perfiles reutilizables para errores, referencias y administración/procedimientos inicialmente; clasificación, marcadores/coordenadas, tablas, limpieza, trazabilidad y validación. Investigación y feedback externo por cada hallazgo, configuraciones reproducibles y verificación local antes de aplicar. Ampliar perfiles solo según necesidad. No es requisito para el hito operativo actual.


## 2026-12-06 — A07-G1 diagnóstico
- [x] GPT-OSS auditoría8192: truncada; razonamiento comparte errores clave de Gemma. No informe final evaluable.
- [ ] ACTIVO: GPT-OSS síntesis A08-A replay, luego evaluación y restauración Gemma.
- [ ] Verificación semántica selectiva, Qwen según valor experimental, orquestador integral. No adoptar auditoría exhaustiva obligatoria sin evidencias.


## 2026-12-06 — A08-A revisado; comparación A07-G
- [x] A08-A síntesis real controlada y revisión manual: PASS con reservas.
- [ ] ACTIVO A07-G GPT-OSS high-temp-low: replay auditoría A07-E2, después síntesis A08-A; conservar evidencias y modelo Gemma de referencia.
- [ ] Qwen y pruebas multidominio según resultados; no asumir superioridad de auditor alternativo.
- [ ] Orquestador integral, permisos previos, suficiencia temática, deduplicación, seguridad, integración UI/agentes.


## 2026-12-06 — A07-F3 completado; síntesis controlada
- [x] A07-F3 recuperación oficial reciente real y gate ALLOW_SEMANTIC_REVIEW.
- [ ] ACTIVO A08-A: síntesis controlada con D2/D7/W17 reales; validar contraste y citas.
- [ ] A07-G comparación semántica Gemma/GPT-OSS/Qwen.
- [ ] Deduplicación global y cobertura de objetivos; control previo de permisos/presupuesto, planificación automática y seguridad del lector.
- [ ] A08 integral autónomo y benchmark multidominio; no confundir con síntesis manual.


## 2026-12-06 — A07-F2 completado
- [x] A07-F2: recuperación local real 7 ventanas,123.89 ms; solo bloqueo recencia.
- [ ] ACTIVO A07-F3: búsqueda y lectura oficial reciente con registro real y límite de lecturas, reusar F2.
- [ ] Validar relevancia y contraste real; síntesis con evidencias admitidas y comparación de verificadores.
- [ ] Control previo general de herramientas/presupuesto, políticas automáticas, SSRF, benchmark multidominio.


## 2026-12-06 — A07-F replay completado
- [x] A07-F1: 3 replays + 8 controles, todos correctos; 0.666 ms.
- [ ] ACTIVO A07-F2: recuperar documentación local real PostgreSQL18.7 y verificar cambio de cobertura estructural usando W1 archivada.
- [ ] A07-F3: registro de eventos y control previo de permisos/presupuesto; búsqueda web reciente con evidencia real; política automática pendiente.
- [ ] A07-G: comparación semántica entre modelos con pruebas equivalentes.
- [ ] A08: investigación integral autónoma local/web.


## 2026-12-06 — actualización A07-E/F (prevalece sobre estado anterior)
- [x] A07-E auditoría aislada Gemma: E1 truncada, E2 completa pero FAIL de fiabilidad; no repetir.
- [ ] ACTIVO A07-F: ejecutar research-gate-v1.py offline; validar replay y controles positivos/negativos antes de conectar registro real y control previo de herramientas, objetivos y presupuesto.
- [ ] A07-G comparación entre modelos y verificación semántica selectiva, sin asumir superioridad.
- [ ] A08 contraste real local/web, seguridad e integración gradual según resultados.
No universalizar umbral temporal de 90 días ni confundir elegibilidad documental con corrección factual.


## 2026-12-06 — prioridad vigente: fiabilidad de investigación
- [x] A04 selección de herramientas (8/8 casos iniciales tras seguimiento).
- [x] A05 recuperación real Haystack, A06 búsqueda SearXNG y A07-A extracción Trafilatura (casos controlados).
- [x] A07-B/C/D diagnóstico de grounding: FAIL/FAIL/PARTIAL; investigación completa no validada.
- [ ] A07-E verificación de afirmaciones en petición aislada, misma evidencia real y respuesta guardada.
- [ ] A07-F control externo de suficiencia, permisos, presupuestos y registro de evidencias.
- [ ] A07-G comparación Gemma/GPT-OSS/Qwen con pruebas equivalentes.
- [ ] A08 contraste real local/web, adaptador RAG generalista y búsqueda temporal.
- [ ] A09 lector seguro (SSRF, redirecciones, límites, contenido no confiable); PDF y extracción técnica.
- [ ] A10 benchmark multidominio/multisemilla, preguntas naturales, controles negativos y holdout.
Aparcar optimización de velocidad y nuevas modificaciones de prompts hasta evaluar arquitectura. Ver [checkpoint](rag/agent/results/20261206/A04-A07-REPORT.md). ChatGPT versiona documentación y scripts nuevos en GitHub; usuario ejecuta localmente.

Actualización: 2026-12-06

## Metodología permanente
Partir de configuraciones exitosas reproducibles, contrastar documentación oficial, GitHub, Reddit, rankings y feedback positivo y negativo. Verificar tanto parámetros del motor como del modelo. Adaptar solo lo necesario y medir cambios controlados. Priorizar fiabilidad factual, herramientas, grounding y agentes antes de velocidad. Explorar nuevos candidatos activamente. No repetir pruebas completadas ni modificar resultados históricos.

## Fases
- [x] Inventario de hardware, modelos y motor.
- [x] Benchmark inicial y exploración GPT-OSS.
- [x] Diagnóstico JSON Schema frente a herramientas.
- [x] Preparar perfiles contrastados.
- [x] Validación preliminar de los seis perfiles; 30 casos ejecutados.
- [ ] Ejecutar cribado nocturno — EN CURSO desde 2026-12-02 22:46 CET; ver CURRENT_STATE.md.
- [ ] Comparar resultados y validar mejores perfiles con holdout.
- [ ] Evaluar nuevos candidatos.
- [ ] Validar tareas reales Hermes, incluyendo tareas largas.
- [ ] Optimizar velocidad, VRAM y consumo (MTP/DFlash solo después de fiabilidad).
- [ ] Seleccionar configuraciones definitivas.

Investigación externa: actividad transversal permanente.
Actualizar CURRENT_STATE.md y CHANGELOG.md tras cada hito. Al retomar un chat, leer primero estos documentos. Distinguir siempre propuesta, ejecución y verificación.

Consultar AGENTS.md y PROJECTS.md al retomar cualquier proyecto técnico.

## Revisión 2026-12-03 (prevalece sobre estados anteriores)
- [x] Cribado nocturno terminado: 1020/1020, comparativa y holdout GPT-OSS registrados.
- [x] Selección provisional Gemma CPU MoE (120/120 contenido, cero críticos), baseline 14.83 TG t/s.
- [ ] EN CURSO: acelerar Gemma con cambios controlados; S01 tuner MoE, después CPU MoE parcial, KV/contexto, hilos/batch, ngram, MTP/DFlash según compatibilidad. Comando entregado, resultado pendiente.
- [ ] Validar finalistas con misma batería y holdout Gemma nuevo; Markdown no es fallo funcional por sí solo.
- [ ] Validar competencia técnica y herramientas reales, Open WebUI/Hermes, RAG y tareas largas.
- [ ] Repetir metodología con otros modelos, GPT-OSS alternativa, nuevos candidatos después.
- [ ] Configuración definitiva y eficiencia energética.
Usuario autoriza adelantar aceleración tras screening fiable, preservando baseline y criterio de fiabilidad; no implica que competencia técnica o agentes estén ya validados. Ver CURRENT_STATE.md.

## Estrategia permanente acordada 2026-12-03: producción y laboratorio
Prioridad inmediata sin desviaciones: terminar aceleración y validación Gemma, competencia técnica, poner Open WebUI y Hermes en uso real con tareas inicialmente de solo lectura. No esperar al resto de candidatos. Una vez operativo, línea de investigación nocturna independiente: evaluar modelos existentes y nuevos gradualmente con el mismo roadbook (investigación oficial/comunitaria, baseline, screening, ajustes controlados, validación independiente, competencia técnica y herramientas reales). Comparar contra configuración operativa con cargas equivalentes; promover solo tras validación, conservar rollback. Coordinar con PBS y consumo; exclusión GPU, ventana de mantenimiento, restauración del servicio operativo incluso ante fallos y verificación de health. Automatización nocturna aún propuesta, no implementada ni autorizada para ejecución inmediata. No interrumpir S01.

## Contexto largo — pendiente acordado 2026-12-03
No olvidar durante validación real Open WebUI y especialmente Hermes: comparar 64K actual con 128K (131072), explorar 256K (262144) solo si útil y viable. Medir contexto efectivamente ocupado, no solo reservado: VRAM/RAM, PP/TG, TTFT, tiempo tarea, recuperación de evidencias principio/medio/final, continuidad de herramientas y conversaciones largas, truncado/compactación y límites efectivos cliente/servidor. Verificar capacidad del GGUF y motor, coordinar KV y cache MoE/MTP; no sacrificar fiabilidad ni retrasar IA operativa por maximizar contexto. S04 16/32K no mejoró pruebas cortas; mantener 64K de referencia. No interrumpir S05. Pruebas pendientes, no ejecutadas.

## HITO — Gemma S08-3 validada en rendimiento y contenido, 2026-12-03
S11 completo: screen 120/120, holdout 300/300, 420/420 contenido correcto, cero críticos, strict_pass=0 por Markdown. Screen PP244.05 TG55.28 t/s, 20673 PP y 76136 TG tokens, aceptación 54483/64548 (84.41%). Holdout PP241.61 TG55.17, 50347 PP y 194776 TG tokens, aceptación 139462/164913 (84.57%). Global ponderado aproximado PP242.32 TG55.20 t/s, 71020 PP y 270912 TG tokens, aceptación 193945/229461=84.52%. Velocidad sostenida 3.72x BASE 14.83, comparación orientativa entre muestras; screen tiempo 1469.44 vs 5435.57s BASE. Perfil seleccionado gemma-speed-s08-3: Q8_0 64K F16 KV flash on CPU MoE cache10240 share0 MTP auxiliar Q8 n-max3 draft-ngl auto. Cerrar fase velocidad y benchmark de contenido, DFlash aparcado OOM. Usuario confirma backup habilitado en prxovi1; incidencia PBS 02/12 pendiente separada. No afirmar cumplimiento estricto JSON, competencia técnica, herramientas reales ni contexto largo todavía. Servicio principal no modificado. Próximo paso exacto: inspeccionar servicios existentes y configuración de despliegue (systemctl list-unit-files/list-units llama, systemctl cat servicio actual y ss -lntp), conservar rollback y preparar perfil Gemma para pruebas reales y competencia técnica SAP/Oracle/Linux/Solaris/Postgres, UI/Hermes read-only. No iniciar nuevos modelos ni optimización sin prioridad operativa. Contextos 128K/256K pendientes.

## Pendiente — acelerar indexación documental tras validar RAG funcional (2026-12-04)
Usuario confirma prioridad: terminar primero calidad/fiabilidad RAG y después optimizar indexación antes de ampliar biblioteca técnica. Catálogo errores Oracle19c en proceso: 9 lotes de1008 embeddings (9072 generados según logs), intervalo medio ~342s, ~2.94 emb/s, total desconocido; CT252 CPU509.5%, 8 hilos, RAM disponible18648.8MiB, swap0, wa0. No cancelar. Investigar documentación oficial de versiones instaladas, GitHub/Reddit casos reproducibles y rendimiento medido antes de cambios: GPU RTX4060Ti temporal (descargar/restaurar Gemma y coordinar PBS), CPU/hilos, batch16 actual, ONNX u otros motores compatibles BGE-M3; validar calidad y throughput sobre corpus pequeño, no reindexar biblioteca existente indiscriminadamente. Posible ventana nocturna de mantenimiento, no implementada. Prioridad actual sigue RAG funcional: completar nuevo PDF, repetir R00/R05, literal/KB_EXEC, completitud, bilingüe y validación Gemma. No cambios de indexación ejecutados.

### Indexación: investigar doble cálculo ya observado
Antecedente recuperado 25–26 noviembre 2026: logs de 816-4554.pdf mostraron 3064 embeddings en primera pasada y otros3064 en segunda. Inspección entonces de OWUI0.13.3 identificó dos destinos file-{id} y UUID Knowledge; reutilización de fragmentos/metadatos pero nuevo cálculo en save_docs_to_vector_db(). Reindexación 41/41 PDFs,7/7 colecciones completada en75662s (21h01m02s). Investigar primero documentación oficial, GitHub issues/soluciones y Reddit sobre reutilización de vectores o flujo de carga soportado que evite doble cálculo, verificar en versión instalada con corpus pequeño. No asumir que doble almacenamiento sea innecesario ni que eliminarlo sea seguro. No confirmado todavía que carga actual del catálogo repita ambas pasadas; contrastar logs al terminar. Mantener prioridad RAG funcional, no modificar código ni interrumpir indexación actual.

## Actualización 2026-12-05 — prioridades operativas (prevalece sobre fases anteriores)
- Skynet 1.0: terminar integridad y recuperación RAG sin LLM, después validar Gemma 4 Q8_0 S08-3 como agente, diagnósticos reales con citas y solo lectura; consolidar baseline y rollback. No tocar inferencia Gemma durante diagnóstico RAG.
- Skynet 2.0: Qwen4-35B-A3B candidato prioritario tras hito RAG funcional; verificar documentación oficial, licencia, GGUF, versión mínima llama.cpp, cuantizaciones Q4_K_M/Q6_K/Q8_0 y memoria efectiva. Evaluar Strata como motor alternativo en entorno aislado, comprobar compatibilidad real y comparar con llama.cpp en hardware Skynet (RTX4060Ti 16GB, Ryzen7900, 192GB RAM). No asumir ventajas de rendimiento. Reutilizar screening, ajustes controlados, holdout y tandas nocturnas masivas; preservar Gemma y coordinar exclusión GPU/PBS/rollback. Descargas, instalación y ejecución aún pendientes.
- Skynet 3.0: agente técnico Hermes con mejor modelo validado (Qwen4 candidato, no seleccionado), herramientas, diagnóstico iterativo, acceso inicialmente de solo lectura y aprobación explícita para cambios.
- Checkpoint RAG R17: 28/28 consultas API sin LLM, results/R17-20261205-214021. XACTS recupera fragmento con definiciones XACTS y WRITES en database-reference.pdf; búsqueda V$ROLLSTAT recupera otro fragmento con USN/RSSIZE. V$ROLLSTAT XACTS recupera continuación en BM25 K5 puesto 5 y híbrido K20 puesto 8; híbrido K5 y enriched K5 no. WRITES y V$ROLLSTAT WRITES no recuperan definición pertinente. ORA-01552 control correcto en los cuatro perfiles. Enriched no mejora; K20 encarece. Hipótesis: separación de contexto estructural entre fragmentos/páginas y ranking; comprobar metadatos y texto completo antes de concluir. Siguiente paso: inspeccionar JSON R17 de Q01/Q02/Q04, identificar páginas y encabezados, confirmar capacidades nativas de expansión de contexto/lectura de páginas de OWUI 0.13.3. Sin reindexar ni parchear. Después probar solución generalizable con corpus y holdout de otros identificadores. No declarar RAG ni agente validados aún.

## Decisión estratégica 2026-12-05 — selección del motor RAG
El usuario autoriza cambiar el motor RAG si existe una alternativa demostrablemente superior en fiabilidad, potencia, escalabilidad, mantenibilidad y valor, o si Open WebUI exige reprogramación sustancial. La interfaz y el motor de recuperación son sustituibles independientemente. Priorizar documentación oficial, versión aplicable, evidencias verificables y contraste de fuentes; no asumir que la documentación local siempre es más actual que la oficial externa. Exigir búsqueda técnica exacta y semántica, continuidad entre páginas, citas, filtrado por versión, indexación incremental, independencia del LLM y recuperación rápida. Evitar deuda técnica y reindexación masiva sin pruebas. Evaluar primero solución nativa acotada y expansión de contexto; comparar alternativas maduras (RAGFlow, Haystack, LlamaIndex) si no cumple. Mantener corpus y Gemma estables.
R19 completado results/R19-20261205-222514: simulación pypdf y LangChain sobre 2487 páginas, sin embeddings; A 6228 chunks; E Merge4096/400/min3000 1591 chunks, max1786 tokens; F Merge6144/600/min4000 1001, max2648; H Merge8192/800/min6000 706, max3183. E/F/H preservan V$ROLLSTAT y cuatro columnas solicitadas en un chunk; otros perfiles no. No demuestra generalización ni ranking. Metadatos de merge solo primera página; riesgo citas y contaminación semántica. BGE-M3 y reranker tokenizer 8192; límite efectivo de inicialización no confirmado. Siguiente paso: prueba de recuperación real aislada con baseline y E (F opcional), casos inéditos y control de citas, comparar expansión vecina sin reindexar; no tocar biblioteca operativa ni Gemma. No adoptar H por menor número de chunks. No repetir simulaciones indefinidamente.

## R20 — congelación del RAG nativo y evaluación alternativa (2026-12-05)
R20: 9 chunks de tres páginas, 7371 caracteres, SQL 19.7 ms, definición completa observada; start_index=0 y duplicidades, orden no garantizado. Sin cambios de índice.
Decisión usuario: aparcar nativo como baseline parcial, evaluar RAGFlow primero, Haystack segundo; no migrar ni desinstalar. Checkpoint detallado y procedimiento de retorno en CURRENT_STATE.md, sección R20. Siguiente paso activo inventario Proxmox y verificación requisitos/versión oficial, VM aislada y benchmark comparativo RF01–RF10. No repetir pruebas nativas ni ampliar parches mientras se evalúa alternativa. Si se retoma, prioridad expansión por API soportada con orden/citas y holdout, Merge4096 experimental como alternativa.

## Actualización 2026-12-06 — dos candidatos RAG instalados (prioridad vigente)
- [x] VM254 RAGFlow v1.0.0 CPU Docker en VM aislada; Elasticsearch operativo.
- [x] CT255 Haystack 3.5.0 nativo + OpenSearch3.10.1, sin Docker en Proxmox.
- [x] BGE-M3 TEI compartido (1024 dimensiones) probado desde ambos; dataset RF creado sin LLM mediante API; smoke test HS BM25/vector correcto.
- [x] Cargar mismo corpus Oracle (dos PDF, 8265 páginas); iniciar RF-A DeepDOC y HS-A PyPDF.
- [ ] EN CURSO: indexaciones. Usuario decide dejar unas horas sin cambios. Próxima acción verificar estados, logs, recuentos y RAM según CURRENT_STATE.md. RF último 20.87% primer PDF, segundo en cola; HS primer PDF extraído 7139 chunks, embeddings en curso. No dar por terminados.
- [ ] Validar recuperación aislada sin LLM: exactitud de códigos, tablas multipágina, vecinos, bilingüe, citas/versiones, evidencia ausente; R14/R17 y casos nuevos. Comparar baseline antes de optimización.
- [ ] Si DeepDOC sigue excesivamente lento, investigar parser de texto nativo (Naive, confirmar configuración versión), workers y reparto CPU/RAM. Propuestas no aplicadas: VM16vCPU/48GB, RF parent-child/table context, HS Docling o ventanas vecinas. Probar extractos; evitar reindexación masiva. RF/HS comparten TEI, tiempos simultáneos no comparables. Fiabilidad antes de velocidad; velocidad de ingestión debe ser viable al ampliar corpus.
- [ ] Seleccionar motor tras pruebas y comprobar integración real Gemma llama.cpp/Open WebUI/Hermes, sin migrar hasta aceptación. Mantener R20 y S08-3 intactos.
- [ ] Después Skynet2.0 Qwen4 y Strata (referencia exploratoria vídeo EdVfuf2MjI0, v0.2.27; verificar Linux/headless/API/Ada, no extrapolar RTX5080); después Skynet3.0 Hermes read-only.
Detalles exactos y comandos de reanudación en CURRENT_STATE.md. Este estado sustituye las acciones de instalación pendientes del 05/12; no repetirlas. Sin cambios de recursos ni producción realizados en este cierre.

## Hito 2026-12-06 11:16 CET — indexación finalizada
- [x] RF-A y HS-A completados, ambos PDF: RF10248 chunks, HS9508. No repetir instalaciones/indexaciones.
- [ ] Prioridad ACTIVA: recuperación real aislada sin LLM, ORA-01552 y V$ROLLSTAT multipágina, después R17/holdout; preservar baseline y registrar resultados.
- [ ] Medir calidad antes de optimizar. VM RF swap2.7GiB, host95GiB disponibles; ampliación RAM propuesta no aplicada. Tiempos concurrentes no comparables. Detalle CURRENT_STATE.md.

## Norma permanente de nomenclatura documental — 2026-12-06
Para toda nueva documentación técnica de Skynet, usar `producto_version_documento_edicion.pdf`, con producto y tipo documental en minúsculas, palabras separadas por guiones y campos por guiones bajos; conservar versión exacta (incluidos puntos) y referencia oficial de edición cuando exista. Si no existe identificador de edición, omitir ese campo (ej. postgresql_18.7_documentation.pdf). Confirmar producto, versión, título y edición mediante portada/metadatos, no inferir por nombre original. Si versión no confirmada usar unknown provisionalmente y revisar antes de tratarlo como fuente específica de versión. Ejemplos: oracle-db_19c_reference_E96196-45.pdf, oracle-db_12.2_reference_E85634-25.pdf, solaris_11.3_zfs-filesystems_E54801.pdf, oracle-fmw_12.2.1.3.0_osb-administration_E97644-03.pdf. Mantener originales Open WebUI intactos (UUID y referencias); normalizar copias en /opt/haystack/library. Registrar correspondencia original-normalizado y hash SHA256, páginas, producto, versión, tipo documental, identificador y fecha de edición cuando confirmada; evitar duplicados y sobrescritura silenciosa. Incorporar metadatos estructurados al nuevo índice (product, version, document_type, document_id, file_name, source_id, page_number, split_id); no depender solo del nombre para filtrar. Preservar corpus e índice skynet-hs-a originales.
Inventario confirmado: 44 PDF, 228.50 MiB, 42273 páginas, Oracle DB 11.2/12.2/19c, Solaris 11.3 y tres manuales con versión pendiente, PostgreSQL 14.25/15.20/16.16/17.12/18.7, Oracle FMW12.2.1.3.0. Manual llamado oracle-ai-database-backup-and-recovery-users-guide.pdf realmente 19c E96241-23 según portada. Script de copia normalizada entregado; ejecución e integridad pendientes de confirmación. Haystack candidato prioritario por BM25+SentenceWindowRetriever nativo (ORA-01552 completo 25ms, V$ROLLSTAT completo 8ms, dos pruebas, no validación general). RAGFlow aparcado, mantener VM254/TEI disponible para Haystack. Próximo paso verificar copias, manifiesto y preparar índice multidisciplinar separado; no reindexar baseline.

## Hito 2026-12-06 — biblioteca normalizada y pipeline versionado
44 PDF copiados a CT255 /opt/haystack/library, comparación multiconjunto SHA256 origen/destino sin diferencias; tamaño lógico 229M, físico du170M, 42273 páginas, 97G libres. Originales CT252 y baseline skynet-hs-a conservados. HS-A duración 7478+3316.4s=10794.4s, RF29576.743s, no comparación controlada. RF-A híbrido ORA-01552 no encontrado y V$ROLLSTAT definición sin columnas, 165/146ms. HS-A BM25 top1 ORA-01552 y V$ROLLSTAT parciales, 40/9ms; vector falló ambos top5, 130/44ms. BM25 + SentenceWindowRetriever window_size1 nativo recupera ambos completos 25/8ms, sin reindexar ni LLM. No generalizar dos pruebas. RAGFlow aparcado, VM254 TEI necesaria. Scripts versionados rag/haystack/index-hs-a.py (exacto original), index-hs-multi-v1.py (propuesta no ejecutada), README.md. Multi índice separado skynet-hs-multi-v1, mismos parámetros HS-A, metadatos filename/ product/version/document_type/document_id/sha256/page_count/title, manifiesto y checkpoint por batch. Próximo paso desplegar script en CT255, inventory-only y canary --limit 1, comprobar recuentos, metadatos y estabilidad de IDs, luego lote completo. Tres Solaris unknown; mapeo origen-destino y fechas pendientes. No afirmar lanzamiento hasta salida usuario. Regla permanente: versionar scripts/pipelines y resultados de aceptación en GitHub sin secretos.

## Hito 2026-12-06 — piloto multi-v1 completado con fontTools
Usuario confirma borrado exclusivo de índice experimental previo de 32 chunks; baseline skynet-hs-a conserva 9508. Piloto v2 con fonttools==4.69.1: Oracle 11.2 backup-recovery-reference E10643-03, 480 páginas, 0 vacías, 584 chunks (mismo recuento anterior), sin avisos CFF en salida mostrada; duración integral 395.2s, 1.478 chunks/s, recuento esperado y OpenSearch 584/584, documentos 1/44, LIMITED RUN COMPLETED. No demuestra equivalencia textual ni calidad de recuperación. Siguiente paso: verificar checkpoint, metadatos estructurados, búsqueda y SentenceWindowRetriever; luego ejecutar mismo script sin --limit bajo flock/nohup y conservar primer documento; verificar skip y conteos. No alterar baseline ni TEI actual.

## Optimización futura — TEI CUDA e indexación masiva (acordado 2026-12-06)
Prioridad posterior a fiabilidad RAG y selección de Haystack, no ejecutar ahora. Estudiar TEI independiente de RAGFlow, preferentemente LXC nativo si viable; conservar BGE-M3, pesos/tokenizer/pooling/normalización/dimensión y configuración, verificar versiones y soporte CUDA/Ada RTX4060Ti 16GB, no asumir compatibilidad de imagen/binarios o precisión. Modo habitual TEI CPU + Gemma GPU. Modo masivo opcional: exclusión GPU/PBS/trabajos activos, detener llama.cpp liberando VRAM, arrancar TEI GPU, comprobar salud y equivalencia CPU/GPU (vectores, similitud y ranking/holdout), indexar pendientes con checkpoints, detener TEI GPU, restaurar TEI CPU y Gemma S08-3 incluso ante fallo, verificar servicio. Medir throughput integral, energía/1000 fragmentos, memoria y calidad; comparar CPU 8/16/24 hilos, GPU precisiones soportadas y batches. No mezclar vectores sin validación; mantener rollback. No migrar, asignar GPU ni apagar VM254 durante indexación actual. Esta es propuesta aprobada para roadmap, no implementación ni prueba de compatibilidad local.

## Hito 2026-12-06 — Haystack migrado a NVMe y TEI GPU adelantado
Usuario decide adelantar TEI GPU para aprovechar jornada, acepta detener Gemma temporalmente. RAGFlow VM254 se conserva, apagar solo tras validar TEI independiente. Host prxsky1: RTX4060Ti 16380MiB, driver620.70.06 CUDA UMD13.5, llama-server15892MiB; RAM187GiB/95 disponible, swap0. ZFS tank-fikwot online 1.52TiB disponibles. Registrado pvesm add zfspool tank-fikwot-rag --pool tank-fikwot/rag --content rootdir --sparse 1 --nodes prxsky1. CT255 migrado con pct move-volume 255 rootfs tank-fikwot-rag --delete 0, rootfs tank-fikwot-rag:subvol-255-disk-0,size=100G, unused0 tank-sata03:subvol-255-disk-0 conservado. Arranque confirmado OpenSearch active running 11:02:48 UTC; índices 584 multi-v1, 9508 HS-A, 3 smoke, todos preservados, yellow por réplica de nodo único. Aviso systemd257 nesting no bloqueante observado, no modificar. Piloto metadata product/version/document_type/document_id/sha256/page_count/title/source_id/page_number/split_id verificados y checkpoint complete true 584. No indexación masiva confirmada. Próximo paso: verificar IP .171 y plantilla, crear CT256 tei en tank-fikwot-rag, Debian13, 8 cores/32GiB/40G, onboot0, unprivileged; GPU dispositivos iguales CT250 /dev/nvidia0,/dev/nvidiactl,/dev/nvidia-uvm,/dev/nvidia-uvm-tools mode0666. Verificar instalación oficial TEI nativa, driver/runtime compatible y equivalencia CPU/GPU antes de cambiar endpoint o apagar VM254. No instalar en host ni alterar Gemma S08-3. PBS no accesible en pvesm status, conservar respaldo SATA por ahora. No eliminar RAGFlow ni disco antiguo sin validación y autorización.


## Hito 2026-12-06 — TEI GPU validado e indexación multi-v1 iniciada
CT256 reconstruido Debian12 (sin volumen duplicado), 8 cores/32GiB/40G NVMe tank-fikwot-rag, IP .171, unprivileged/onboot0. Driver userspace 620.70.06 coincidente host, nvidia-smi copiado manualmente desde host a /usr/local/bin (actualizar coordinadamente); paquete dummy evitado. CUDA mínimo 16 paquetes, nvcc12.9.86, GCC12.2, CUDA_HOME /usr/local/cuda-12.9, ldconfig configurado. TEI v1.8.2 nativo candle-cuda SM89, commit d7af1fcc509902d8cc66cebf5a61c5e8e000e442, /opt/tei/bin/text-embeddings-router. Modelo original CPU copiado a /opt/tei/models/bge-m3, pesos SHA256 b5e0ce3470abf5ef3831aa1bd5553b486803e83251590ab7ff35a117cf6aad38 coincidente. Gemma llama-server-gemma-optimized.service CT250 detenido temporalmente, no deshabilitado. TEI tei-gpu.service activo, no habilitar arranque automático por conflicto GPU; FP16 CLS 8192 max input, 16384 batch tokens, 8 batch requests, 32 client batch, 512 concurrent, 8 tokenizer workers, auto_truncate false (CPU true), CPU FP32. GPU .171:6380, CPU .169:6380. Validación 8 consultas cortas cos min .99998301, 7.90x; 64 chunks reales media303 palabras, batch8, CPU40.856s/1.57 chunks/s, GPU0.660s/97.01 chunks/s, 61.93x, cos min .99992498 media .99998351 max .99999072, 64/64 >.999. Ranking exacto por coseno sobre 584 vectores CPU: 10/10 TOP1, conjuntos TOP5 y TOP10 coinciden, no demuestra orden interno ni equivalencia universal ni calidad sobre nuevo índice GPU. Aceptación preliminar para continuar conservando piloto CPU. Script rag/haystack/index-hs-multi-v1.py TEI_URL parametrizado con CPU default, commit b3b59b9e8739126c9b9f612f203683b049169773, despliegue CT255 confirmado. Lanzamiento GPU bajo nohup/flock, log /opt/haystack/hs-multi-v1-gpu-*.log, 44 PDFs/42273 páginas, piloto 584 preservado, baseline HS-A 9508 intacto antes del lanzamiento. Usuario confirma indexación activa: un PDF 452 chunks completado en 17.2s (26.28 chunks/s integral), siguiente oracle-db_11.2_reference_E40402-18.pdf extracción hasta 1100 páginas. GPU muestras 1306MiB/59–63W/0–9%/33–35.47C; muestreo no prueba saturación. No optimizar ni interrumpir. Siguiente paso: verificar fin, checkpoint 44/44 y recuento OpenSearch, benchmark recuperación multidisciplinar real. Restaurar Gemma tras parar TEI GPU; preservar TEI CPU hasta disponer alternativa funcional, RAGFlow VM254 no borrar. Pendientes limpieza tras validación: antiguo unused0 SATA CT255 (PBS no accesible anteriormente, verificar backup/autorización), /tmp/rag-corpus y hashes origen/destino tras preservar manifiesto, artefactos compilación TEI, estados/logs redundantes previa identificación. No borrar evidencias ni modelos activos. Diseñar modo CPU independiente y coordinación GPU/PBS/restore posteriormente. Este hito sustituye instrucciones anteriores de instalación y lanzamiento pendientes.


## Hito 2026-12-06 — indexación multi-v1 completa y principio de selección tecnológica
Usuario confirma salida final INDEXING COMPLETED: 44/44 PDFs, manifiesto 42273 páginas, Expected chunks 50282 y OpenSearch count 50282. Último documento 894 páginas, 0 vacías, 146 chunks, 22.1s. Duración integral global aún no medida; no presentar proyección de 29.62 min como tiempo real. Indexación completa, no repetir. Siguiente paso: verificar checkpoint/manifest/índices, duración real, benchmark de recuperación multidisciplinar (BM25, vector, híbrido y ventanas nativas, versiones, citas y ausencia de evidencia); conservar HS-A y piloto CPU. TEI GPU sigue activo hasta decidir transición, Gemma detenida temporalmente; mantener CPU TEI VM254 hasta alternativa independiente validada. Limpieza y restauración pendientes según hito anterior.
Decisión metodológica explícita del usuario: ninguna herramienta tiene permanencia garantizada por elección histórica. Tras validar recuperación y Gemma+RAG, evaluar interfaz Open WebUI frente a alternativas mediante requisitos, documentación oficial/GitHub, casos reales, instalaciones aisladas y pruebas equivalentes. Después aplicar misma metodología a agentes, Hermes baseline no ganador por defecto; OpenClaw, Agent Zero y OpenBot (identidad exacta por aclarar) solo candidatos exploratorios, lista abierta. Priorizar fiabilidad técnica DBA/Sysadmin, integración local, herramientas, memoria, MCP/API/SSH, monitorización, permisos, trazabilidad y recuperación de errores. Estética retro secundaria. No instalar ni sustituir componentes antes de aceptación; estabilidad operativa, libertad tecnológica. Aplicable también a motores de inferencia, modelos, embeddings y RAG. No reabrir pruebas completadas sin nueva evidencia. Domótica Gijón independiente es idea discutida, no instalación confirmada.


## Medición final confirmada 2026-12-06 — multi-v1
44/44 PDF, 42273 páginas, 50282 chunks checkpoint=OpenSearch, índice 507.9 MB, UUID conservado T6vEpsbIRee5D3B7Jf_S7A; HS-A intacto 9508. Duración GPU real 32.22 min, 25.71 chunks/s (49698 nuevos), no confundir con 97.01 chunks/s solo embeddings. 25 páginas sin texto extraído, revisar causa. Distribución: Oracle DB 11.2 6 PDF/3484 páginas/4186 chunks; 12.2 6/5433/5615; 19c 10/14589/17453; FMW12.2.1.3.0 5/651/601; PostgreSQL14.25 1/2960/4029,15.20 1/3004/4089,16.16 1/3074/4161,17.12 1/3120/4232,18.7 1/3178/4325; Solaris11.3 9/1150/1305, unknown 3/1630/286. Baja densidad Solaris unknown requiere inspección, no inferir fallo. Próximo paso: inventario detallado de nombres, páginas vacías, mapping y APIs nativas disponibles, preparar benchmark de recuperación con evidencia de PDF, separar controles conocidos y holdout. No reindexar ni cambiar configuración.


## 2026-12-06 — auditoría documental completa (solo lectura)
44 PDFs/42273 páginas, 344.37 s, 41 OK y 3 REVIEW (únicamente Solaris unknown). Todos los hashes, páginas y recuentos por nombre/hash/producto/versión concuerdan con manifiesto y checkpoint; 50282 chunks. Los 41 sin alertas contienen 49996 chunks, conservar. PyPDF 7.2.0 y Poppler 25.03.0 -layout: mismos recuentos de páginas vacías, cero páginas sospechosas en esos 41 según umbrales heurísticos. Oracle19c errores 2016962 vs 2016959 palabras; Reference 706236 ambas. No equivale a certificación de contenido de cada chunk ni de tablas. Solaris antiguos: 817-0403-19 300 páginas 27425/81479 palabras, 281 sospechosas, 66 chunks; E29492-03 436 páginas 34482/121864, 402 sospechosas, 74 chunks; 816-4554-22 894 páginas 69940/259782, 823 sospechosas, 146 chunks. PyPDF plain/layout concatenan palabras, Poppler default/layout recuperan espacios; default elimina guiones técnicos en OSB p100, layout conserva guiones y columnas pero no une identificadores partidos. Decisión explícita: mantener ambos extractores y seleccionar por documento mediante auditoría previa, no imponer universal ni reindexar 41 sin evidencia. Gestor futuro debe incorporar control de calidad, extractor/versión/modo, revisión de discrepancias y verificación posterior. Próximo paso: generar y validar reemplazos para 3 PDFs con Poppler layout, preservar resto, verificar página y metadatos, preparar sustitución segura con rollback y reconciliar manifiesto/checkpoint; no se ha modificado índice. Después benchmark recuperación. No prolongar comparación de extractores ahora. Versiones Solaris 10 a corroborar con fuente oficial antes de renombrar; edición original preservada.


## 2026-12-06 — reparación selectiva Solaris ejecutada y reconciliada
Poppler 25.03.0 -layout sin normalizar generó 6710 chunks (medias 75–85 palabras reales); normalización horizontal `[ \\t]+` a un espacio, preservando saltos de línea/página y guiones, dio 320/476/1018 =1814 chunks (medias305.4/307.2/306.2). Puede reducir separación visual de columnas; validar recuperación. Staging skynet-hs-solaris-repair creado con TEI GPU FP16 BGE-M3, 1814 embeddings finitos no nulos dimensión1024, 61.65s. BM25 filtrado sobre tres manuales: UFS TOP1 procedimiento legible, shells TOP1 tabla 4-15, IP local TOP1 referencia pertinente y TOP2/3 contexto, procedimiento completo no demostrado. Sustitución confirmada por usuario: SOLARIS REPAIR COMPLETED, 49996 originales preservados, 286 retirados por IDs, 1814 incorporados y verificados contra staging antes de borrado, OpenSearch=checkpoint=51810. Rollback /opt/haystack/hs-solaris-repair-rollback.json contiene estado anterior y 286 originales con embeddings, IDs nuevos; staging aún pendiente de limpieza. Nombres y versión unknown deliberadamente conservados, manifiesto sin cambios; metadatos extractor poppler, extractor_version 25.03.0, extractor_mode layout, normalization horizontal-whitespace en nuevos chunks y checkpoint. No afirmar certificación exhaustiva de recuperación. Próximo: verificar integridad de reemplazos en índice final y prueba BM25 allí, corregir clasificación Solaris con fuente oficial y coherencia de nombres/manifiesto/state (no renombrar sin verificar), conservar rollback hasta cierre, limpiar staging cuando validado. Versionar procedimiento reproducible y selección de extractor por documento en gestor futuro, no ejecutar indexador original para reconstruir Solaris sin adaptar política. Después benchmark HS01–06; no repetir auditoría ni indexación de los 41. TEI GPU activo última comprobación, Gemma aún pendiente de restauración.


## 2026-12-06 — integridad final del corpus corregido confirmada
Usuario aporta CORPUS INTEGRITY OK: 44/44 documentos, 0 errores, 51810 chunks; recuento individual por file_name y sha256 coincide con checkpoint para todos. Solaris reparados 320/476/1018. Auditoría estructural cerrada; no repetir extracción ni recuentos generales salvo cambios. Pendientes: staging y rollback (conservar hasta verificar contenido final y respaldo), clasificación Solaris unknown, reproducibilidad del indexador y benchmark HS01–06. No confundir integridad de recuentos con calidad de recuperación. Siguiente paso: comprobación de equivalencia de staging y reemplazos finales y benchmark inicial, sin modificar corpus.


## 2026-12-06 — cierre de staging Solaris
REPAIR CONTENT VERIFIED: 1814/1814 documentos comparados por _source íntegro incluidos embeddings en índice principal contra staging. DELETE skynet-hs-solaris-repair acknowledged true. Índice principal 51810 docs, 529.4 MB, 380 docs.deleted, UUID T6vEpsbIRee5D3B7Jf_S7A; HS-A 9508 intacto. Staging eliminado, no repetir reparación. Rollback local conservado hasta respaldo válido. Clasificación Solaris unknown y adaptación reproducible del indexador pendientes, no bloquear screening con filtros actuales. Siguiente paso: screening recuperación HS01–06 con controles conocidos, evidencia y latencias; después benchmark amplio y holdout. No force merge ni reindexación.


## 2026-12-06 — screening recuperación y filtrado eficiente
Screening HS01–06 ejecutado sobre 51810 chunks, 12 consultas, filtros explícitos producto/versión, BM25/vector top10 y RRF top5, ventanas ±1/2. Resultados preliminares: BM25 candidato correcto ORA-01552 y V$ROLLSTAT, vector semántico español ASM relevante, RRF puede diluir precisión, ventanas aumentan contexto; previews 600 caracteres no permiten certificar completitud. Primera vectorial 339.9ms, posteriores típicamente pocos ms; latencias reutilizan resultados, no peticiones independientes. Prueba separada efficient_filtering False/True con 6 consultas: hits 10/10,7/10,9/10,2/10,10/10,8/10 respectivamente; total46/60 ->60/60, TOP1 conservado en las seis; tiempos True 42.95,8.39,8.47,2.86,14.84,8.87 ms excluyendo embedding. Adoptar True para screening siguiente (no configuración persistente aplicada). No equivale a mejora de relevancia. Próximo paso: evaluar contextos completos contra evidencia local, comparar pesos RRF y top-k/ventanas solo tras medir calidad; no parchear ni reindexar. Objetivo propuesto >=95% recuperación completa y cero errores críticos no detectados. Pendientes anteriores de reproducibilidad, clasificación, rollback y TEI CPU/Gemma siguen abiertos.


## 2026-12-06 — regresiones históricas ORA-01552 y V$ROLLSTAT superadas
Sobre corpus final 51810, BM25 top1 con filtros oracle-db/19c y SentenceWindowRetriever nativo ±1. ORA-01552: error-messages E95938-07, chunk split2628 start page2204; original contiene mensaje/causa y acción truncada, ventana completa acción hasta create an undo tablespace y siguiente ORA-01553; latencia medida 8.08ms. V$ROLLSTAT: Reference E96196-45 split1917 start page2114; original 4/19 columnas, ventana 19/19 incluyendo WRITES, XACTS y CON_ID hasta siguiente sección V$ROWCACHE; latencia 4.37ms. Ambos controles de recuperación completos, no equivalen a validación de respuesta LLM ni benchmark general. Contexto contiene secciones vecinas irrelevantes y cita debe distinguir página inicial del chunk y páginas reales de evidencia. Próximo paso: benchmark de screening completo con evidencia local por consulta, comparar perfiles y pesos/top-k solo según resultados. No modificar índice ni parchear motor. Mantener filtrado vectorial eficiente. No repetir estos dos controles salvo regresión/configuración nueva.


## 2026-12-06 — screening calidad 24 consultas, 168 evaluaciones
Usuario confirma QUALITY SCREENING COMPLETED, 0.62s total (reutilización de búsquedas, calentamiento embedding excluido), 51810 chunks, efficient_filtering=True. PASS/PARTIAL/FAIL; mediana/p95 ms; palabras medias: HS01 17/4/3 2.62/5.53 1590; HS02 15/6/3 7.59/13.82 1529; HS03 15/9/0 10.47/16.85 1546; HS04 21/1/2 5.00/8.27 4214; HS05 21/3/0 12.51/18.91 4147; HS06 21/3/0 13.23/18.95 6725; HS07 17/3/4 4.00/6.88 871. WrongVersion=0 en todos (filtros explícitos, no selección automática). HS04 falla Q05/Q17, parcial Q24; HS05/06 parciales Q15/Q16/Q17. Unión teórica HS04+HS05 cubre 23/24 (95.83%), NO resultado de routing real. Q17 bloqueos PG español único sin PASS en ningún perfil. HS06 añade 62% contexto vs HS05 sin ganancia de cobertura, depriorizar. Evaluador provisional usa presencia de subcadenas globales, no prueba pertenencia a sección ni precisión semántica; verificar evidencia local y falsos positivos antes de aceptación. Siguiente paso: diagnosticar Q15/Q16/Q17 y Q05/Q24 con candidatos completos, probar pesos RRF 70/30 y 30/70, preservar baseline, considerar routing bilingüe/identificador y reranker solo si aporta valor. No reindexar ni cambiar infraestructura. Benchmark 100 y holdout pendientes.


## 2026-12-06 — RRF pesos fijos descartados como mejora
120 evaluaciones/0.60s reutilizando retrieval; HS05 50/50 21 PASS,3 partial,0 fail, mediana11.26ms p95 15.17ms,4147 palabras; HS08 70/30 y HS10 80/20 19/3/2; HS09 30/70 y HS11 20/80 16/6/2. Ninguna ganancia vs HS05. HS08/10 regresiones Q05/Q24; HS09/11 Q01/Q02/Q06/Q13/Q18. Q15/Q16/Q17 pendientes en todos. Mantener HS05 baseline, no seguir barriendo pesos fijos. Próximo diagnóstico: unión con cuotas BM25/vector y deduplicación por ID, comprobar presencia de candidatos antes de expansión; Q17 reformulación inglesa independiente sin introducir respuesta esperada. Comparar misma batería antes de adoptar. Evaluador provisional por subcadenas, no aceptación semántica. No cambios persistentes de índice/configuración.


## 2026-12-06 — recuperación complementaria, diagnóstico focalizado
HS12 BM25 top2+vector top2, HS13 3+3, HS14 5+5, HS15 3+2, deduplicación ID y ventana ±1: los cuatro recuperan todas las evidencias provisionales de Q05/Q15/Q16/Q24; Q17 español parcial 2/3 (falta locktype) en todos. Q17 traducción inglesa sin insertar respuesta: HS14 PASS 3/3, HS12/13/15 parcial. BM25 TOP1 en Q15 contiene 4/4 y Q16 TOP2 5/5, vector prioriza zonas iniciales del manual; unión protege candidatos exactos. HS12 candidato compacto, todavía no probado sobre las 24 consultas. Antes de optimizar Q17, verificar contextos reales y validez de exigir locktype para pregunta sobre bloqueos activos; no cambiar criterio retrospectivamente sin registrar versión del evaluador. Próximo: inspección contextual focalizada Q17 y validación de HS12–15 sobre batería completa con evaluación provisional comparable. No cambios persistentes ni reindexación.


## 2026-12-06 — screening bilingüe HS16–19
8 consultas (Q05/Q17/Q20/Q24/Q25–28), 32 evaluaciones en 0.24s, traducciones manuales fieles, top2 BM25 + top2 vector, dedup ID, ventana ±1, efficient_filtering=True. HS16 ES/ES 7 PASS 1 partial; HS17 EN/ES 7/1; HS18 EN/EN 6/2 (regresión Q27 pg_stat_activity); HS19 BM25 RRF ES+EN/vector ES 7/1; cero FAIL. Q17 parcial en todos por locktype, pero inspección previa de vector TOP1 y ventana confirma sección 27.3 Viewing Locks y referencia a 53.13, relevante para pregunta general; mantener métrica original, revisar rúbrica semántica independiente. HS17 contexto medio 2693.375 palabras vs HS16 3204.125, aprox16% menor; referencias aparentemente más pertinentes en ASM/ZFS/rollback, no certificación semántica. Traducción automática no evaluada ni incluida en latencias. Preferir documentación original inglesa, aceptar fuentes españolas cuando proceda; no traducir corpus ni reindexar. HS17 candidato bilingüe, HS16 baseline sin traducción; siguiente paso comparar recuperación complementaria HS12–15 sobre 24 originales (y 4 nuevas separadas), congelar candidato y construir benchmark riguroso 100/holdout. Evitar más barridos de idioma/pesos sin nueva evidencia. Pendiente versionar scripts y evidencia completa, CPU TEI, clasificación Solaris, rollback/respaldo.


## 2026-12-06 — criterio de idioma explícito del usuario
No dar por definitiva ninguna configuración, incluyendo idioma, traducción, embeddings, recuperación y generación. Español es preferencia de interacción, no requisito arquitectónico; si introduce una penalización demostrada en fiabilidad, aceptar flujo íntegramente inglés. Mantener control monolingüe inglés frente a original y BM25 inglés/vector original, con traducciones fieles sin pistas añadidas, mismos filtros/candidatos y evidencia; medir coste de traducción por separado cuando se automatice. Evaluar también idioma de razonamiento/generación de Gemma posteriormente. No declarar ganador por ocho consultas ni imponer traducción automática. Prioridad exactitud técnica y evidencia reproducible.


## 2026-12-06 — representatividad del benchmark: diagnóstico log-first
Usuario señala que una parte posiblemente mayoritaria del diagnóstico comienza con logs/trazas en inglés (60% y 99% son estimaciones, no métricas verificadas). Incorporar casos realistas log-first, errores y salidas de consola originales, consultas mixtas log inglés + instrucción española, frente a control íntegramente inglés. Preservar literalmente identificadores, comandos, mensajes y versiones; no traducir logs ni documentación original. Medir cobertura semántica, errores críticos, latencia extremo a extremo y complejidad operativa; si inglés ofrece mejora o simplificación significativa, adoptarlo internamente, dejando español como interacción opcional. Propuesta de 60/25/15 para carga representativa (log-first/consulta semántica/identificadores), separada de estratos de dificultad y casos negativos; ajustar según experiencia real. No alterar screening de finalistas en curso.


## 2026-12-06 — despliegue Git de Haystack y benchmark masivo versionado
Usuario confirma `git pull --ff-only` correcto en CT255 `/opt/skynet-repo` después de configurar deploy key de solo lectura y alias SSH github-skynet; no almacenar claves ni credenciales. Nueva norma operativa para Skynet: herramientas reutilizables nacen versionadas en GitHub, despliegue mediante pull --ff-only, checkout separado de datos y servicios, no force reset. Creado `rag/haystack/benchmark/datasets/mass-screen-v1.json` (40 entradas: 28 conocidas, 12 logs sintéticos derivados; commit 9682333e60324306cead354d6923b3bb47504001), `rag/haystack/benchmark/hs-mass-screen-v1.py` (300 perfiles, 12000 evaluaciones, commit 78784d0654a0de06364b25c90975ad485a8de5b3) y README (98473fca58602b8be7b4c960d1ddd1816c31e65c). Runner guarda resultados/contextos comprimidos fuera del clon en /opt/haystack/benchmark/results, TEI GPU por defecto con --tei-url configurable; compara unión/RRF/BM25/vector, OO/EO/EE, top-k 1/2/3/5/10 y ventanas 0/1/2. Métrica provisional de subcadenas, no aceptación semántica; latencias estimadas reutilizando operaciones, traducción manual excluida. Scripts subidos pero ejecución aún no confirmada. Siguiente paso exacto: cd /opt/skynet-repo; git pull --ff-only; git log -1 --oneline; /opt/haystack/venv/bin/python -u /opt/skynet-repo/rag/haystack/benchmark/hs-mass-screen-v1.py. Analizar top20, familias/idiomas y pendientes, conservar evidencia, seleccionar candidatos para benchmark independiente. No instalar componentes ni reindexar. El screening previo de 336 evaluaciones no fue confirmado; queda absorbido en el barrido masivo (no repetirlo aparte). Pendientes anteriores no resueltos se mantienen.


## 2026-12-06 — MASS SCREEN V1 completado en CT255
Usuario confirma MASS SCREEN COMPLETED: 12000 evaluaciones, 40 entradas (28 desarrollo/12 variantes sintéticas), 300 perfiles, 6678 contextos únicos, 26.91s, resultados /opt/haystack/benchmark/results/20261206-135104-183977. U-EO-B10-V5-W2 40/40, 28/28 dev,12/12 logs,40/40 single,17608 palabras,p95 estimado15.84ms; U-EO-B10-V10-W2 40/40,22751 palabras,17.23ms. U-OO-B1-V5-W2 39/40,27/28 dev,12/12 logs,7683 palabras,13.12ms, pendiente Q17; U-EO-B10-V2-W1 39/40,8989 palabras, pendiente L10; U-EE-B5-V10-W1 39/40,11092 palabras,38/40 single; U-OO-B3-V3-W1 38/40,4609 palabras,12.74ms,0 FAIL; U-OO-B2-V2-W1 37/40,3093 palabras,1 FAIL; RRF-OO-K5-W1 36/40. Mejor RRF 39/40, BM25 puro y vector puro 31/40. L10 replication log solo24/300 PASS; Q17 63/300; L07 114/300; Q06 122/300; L09 130/300. En comparaciones pareadas compactas OO generalmente iguala/supera EO/EE; no imponer traducción universal. Resultados por subcadenas, no fiabilidad semántica, no holdout; latencias estimadas con reutilización, traducción e inferencia excluidas. 40/40 single significa coocurrencia textual en una ventana, no prueba de sección correcta. Próximo: análisis offline de artefactos completos para Pareto, evidencias por caso y distribución de contexto; seleccionar pocos finalistas y crear benchmark independiente con rúbricas verificadas. No repetir screening ni cambiar índice. Código y dataset desplegados correctamente vía Git.


## 2026-12-06 — análisis Pareto confirmado por usuario
CT255 pull fast-forward 98473fc..280c813 y ejecución de analyze-mass-screen-v1.py sobre resultados 20261206-135104-183977, ANALYSIS COMPLETED sin retrieval. Finalistas propuestos para validación independiente: F1 U-OO-B3-V3-W1 38/40, 0 FAIL, 0 WRONG, media4609, p95 palabras5457, max6340, p95 estimado12.74ms; Q17 falta locktype y L10 faltan pg_stat_replication/sent_lsn/write_lsn/replay_lsn. F2 U-OO-B1-V5-W2 39/40, 0 FAIL/WRONG, media7683,p95 8884,max10615,13.12ms, pendiente Q17. F3 U-EO-B10-V5-W2 40/40, media17608,p95 21776,max22080,15.84ms, 0 FAIL/WRONG. F1 reduce media 73.82% vs F3. Controles U-EE-B5-V10-W1 39/40 media11092 y RRF-OO-K5-W1 36/40 media4117. Pareto incluye alternativas compactas con fallos completos, no priorizarlas frente a F1 sin nueva evidencia. Q17 criterio locktype previamente cuestionado; conservar métrica original. L10 difícil 24/300 PASS. No sobreajustar esos dos casos. Próxima fase: dataset nuevo con fuentes locales verificadas, perfiles congelados, contrastar CPU/GPU, luego Gemma. No repetir screening. No afirmar cobertura semántica ni selección automática de versión.


## 2026-12-06 — validation-v1 GPU y fragmentación de identificadores confirmada
Preflight local 89/90 positivas con evidencia candidata, V087 REVIEW_TERMS por ESTD_PGA_CACHE_HIT_PERCE salto de línea NTAGE en Oracle12.2 Reference sección8.117 p8-112; 9 negativos sin ancla y SAP fuera de corpus. V021 cuota encontrada en ORA vecino: runner corrige rúbrica y exige Cause/Action dentro de bloque ORA. Dataset logs60 sintéticos, semantic25, identifiers15 (10 negativos), runner commit93e47f6. Usuario confirma 500 EVALUATIONS COMPLETED 9.07s, /opt/haystack/benchmark/results/validation-v1-gpu-20261206-140639-915665. F1 69/90 evidencia candidata,13 partial,8 miss,4549 palabras,p95 retrieval9.47ms instrumentado14.35; F2 74/12/4,7649,9.03/14.23; F3 81/7/2,18514,9.42/21.21; F4 81/8/1,11238,10.0/20.55; F5 67/12/11,4113,9.29/13.04. Todos wrong=0 con filtros explícitos y 10/10 negativos sin ancla (no abstención). F4 inglés completo igual cobertura F3 con 39.3% menos palabras, pero confusión idioma/profundidad/ventanas; no atribución causal. Pendientes comunes F3/F4 V023,V046,V056,V074,V080,V083,V085; unión teórica 83/90, no routing probado. V087 candidato en todos con normalización específica del evaluador. Usuario confirma mediante scan real de OpenSearch dos ocurrencias ESTD_PGA_CACHE_HIT_PERCE\nNTAGE\nNUMBER en Oracle12.2 Reference E85634-25, split824 chunk_page1071 y split1611 chunk_page1957. PyPDF y Poppler reproducen fragmentación de maquetación; no asumir que es un fallo de tokenizador o frontera de chunks. No se ha modificado índice. Se añade auditoría conservadora SQL de solo lectura `rag/haystack/benchmark/audit-wrapped-identifiers-v1.py` commit b3dcced34da14c3ec8b49667a8e409e32e366cb2; escanea 51810 chunks, registra candidatos y metadatos en /opt/haystack/benchmark/identifier-audit-v1.json, no correcciones automáticas. Próximo paso: git pull --ff-only y ejecutar auditoría; valorar extensión y falsos positivos antes de reparar. Diseñar normalización verificable generalizable con original preservado y control de calidad en gestor documental; no unir indiscriminadamente. Comparativa CPU misma batería, revisión offline de evidencia pendiente y Gemma siguen pendientes. No aceptar métrica textual como fiabilidad semántica ni reindexar masivamente por un caso.


## 2026-12-06 — auditoría de identificadores partidos completada
Usuario confirma AUDIT COMPLETED, 51810 chunks escaneados sin escrituras, 1060 ocurrencias candidatas, 239 cadenas distintas, 6/44 documentos candidatos. Distribución: Oracle19c Reference417/222 distintos, 12.2 Reference398/210,11.2 Reference228/129,12.2 Backup Reference8/4,11.2 Backup Reference6/2,19c Backup Reference3/1. Tres Reference concentran 1043/1060=98.4%. Patrón V087 seis ocurrencias globales. No confundir ocurrencias con defectos únicos ni asumir ausencia en otros documentos/patrones. Ejemplos FINAL_BLOCKING_SESSION_STATUS, IO_CELL_OFFLOAD_ELIGIBLE_BYTES, TIME_SINCE_LAST_WAIT_MICRO y ESTD_PGA_CACHE_HIT_PERCENTAGE. Reporte /opt/haystack/benchmark/identifier-audit-v1.json. Decisión propuesta: resolver ahora normalización técnica selectiva, sin unir líneas indiscriminadamente, conservar originales, evitar reindexación total; verificar primero. Subido `rag/haystack/benchmark/verify-wrapped-identifiers-v1.py` commit d61d2cacb356df6542da489b9600fa65cb1850fa: escaneo read-only para corroborar identificadores intactos con coincidencia exacta y distinguir misma versión/otra versión/no verificado, recuento de chunks únicos y ejemplos; salida /opt/haystack/benchmark/identifier-verification-v1.json. La coincidencia intacta no prueba pertenencia a la misma vista ni autoriza corrección automática. Siguiente paso: git pull --ff-only y ejecutar verificador, revisar casos sin corroboración y evidencia estructural, diseñar reparación reversible preservando provenance, offsets/overlap y coherencia de embeddings; benchmark antes/después, sin modificar índice hasta aprobar plan. Auditoría conservadora solo patrón SQL de dos líneas y datatype; generalización SAP/Linux/Java queda por diseñar. CPU/Gemma pendientes, no desviar indefinidamente.


## 2026-12-06 — verificación de identificadores partidos completada
Usuario confirma 51810 chunks escaneados, 585 chunks candidatos únicos (1.13%), 1060 ocurrencias, 239 identificadores distintos, 562 combinaciones producto/versión/identificador. SAME_VERSION_INTACT 137 ocurrencias/65 combinaciones; OTHER_VERSION_INTACT 192/83; UNVERIFIED 731/414. Reporte /opt/haystack/benchmark/identifier-verification-v1.json. Ausencia de ocurrencia intacta no invalida reconstrucción: maquetación repetida entre versiones. Se observan candidatos terminados en 1 (p.ej. APPLIED_MESSAGE_CREATE_TIME1, MAX_PROT_CALLS_PER_REQUEST1), potenciales notas al pie, no autorizar unión automática. Próximo: validar geometría de tabla y/o referencia independiente de la misma versión (HTML oficial o diccionario Oracle local autorizado), distinguir superíndices, preparar corrección selectiva reversible y comprobar embeddings/overlap antes de escrituras. No se ha modificado índice. Mantener objetivo CPU/Gemma y no prolongar auditorías sin impacto demostrado.


## 2026-12-06 — geometría PDF confirmada y plan de normalización selectiva
Usuario confirma GEOMETRY CHECK COMPLETED: seis PDFs (480,1306,522,2377,525,2487 páginas respectivamente), 870 coincidencias geométricas (4,188,6,329,2,341), 559 pares archivo/fragmentos corroborados, 1042/1060 ocurrencias auditadas con corroboración del mismo par en el archivo (98.3%), 18 restantes. No equivale a validación individual de 1042 ocurrencias. Ejemplo ESTD_PGA_CACHE_HIT_ + PERCENTAGE Oracle11.2 p625 y1021 con alineación x90, distancia vertical9 y NUMBER en columna siguiente. Cero REVIEW_DIGIT_SUFFIX geométricos no significa ausencia de notas al pie: sufijos numéricos quedan excluidos de automatización. Sin escrituras al índice. Decisión: normalizar antes del splitter, solo seis documentos, conservar PDFs y otros38; verificar por página y recuento exacto, no corregir por simple coincidencia global. Nuevo dry-run `rag/haystack/benchmark/plan-identifier-repair-v1.py` commit1dbb87397acd1a697895fe1058caefa3259e064a; lee geometría/auditoría/manifiesto, verifica SHA PDF, extrae PyPDF original, aplica patrón exacto de dos líneas y datatype únicamente en misma página con recuento coincidente, excluye sufijos numéricos, reproduce splitter300/50 y compara IDs y hashes del contenido original contra índice. Reporte /opt/haystack/benchmark/identifier-repair-plan-v1.json. Sin embeddings ni escrituras índice. Próximo: git pull --ff-only y ejecutar dry-run; comprobar reproducción exacta, recuento ediciones/omitidas y cambios de chunks; solo después staging, embeddings, comparativa y rollback antes de reemplazar. No afirmar HTML verificado en esta fase ni certificación semántica. CPU/Gemma pendientes.


## 2026-12-06 — dry-run normalización identificadores aprobado técnicamente, staging preparado
Usuario confirma DRY RUN COMPLETED: seis documentos originales reproducidos exactamente por IDs y hashes de contenido. Chunks antes/después iguales por documento: Oracle11.2 backup reference584, reference1449; 12.2 backup reference619, reference2091; 19c backup reference636, reference2369; total7748. Ediciones por documento 4/184/6/329/2/341=866 físicas; cuatro pares omitidos en 11.2 Reference por discrepancia de recuento. Plan /opt/haystack/benchmark/identifier-repair-plan-v1.json. Corpus total esperado51810, otros44062 intactos. Igual recuento no implica mismos límites/IDs. Nuevo script `rag/haystack/benchmark/stage-identifier-repair-v1.py` commit b7a893cc6ca71c161b9c8ae174c7a4e97208b348: reproduce plan por página, verifica hashes PDF/texto y chunks originales, split300/50, source_id y split_id, añade provenance de normalización, crea exclusivamente skynet-hs-identifier-repair-v1 si no existe, TEI GPU .171:6380 (TEI_URL configurable), batch8/32, verifica embeddings1024 finitos no nulos, recuento7748 y hashes de contenido staging, registra IDs antiguos/nuevos y hashes en /opt/haystack/benchmark/identifier-stage-v1.json. No escribe main ni state, no borra staging preexistente. Pendiente ejecución usuario. Siguiente: git pull --ff-only y ejecutar staging; validar recuperación exacta de identificadores y regresiones con comparación controlada, preparar sustitución reversible y coherencia de metadatos/checkpoint; no modificar main hasta validar. Cuatro pares omitidos y otros patrones no cubiertos siguen pendientes de gestor documental, no afirmar reparación exhaustiva. CPU/Gemma pendientes.


## 2026-12-06 — staging de normalización completado
Usuario confirma STAGING VERIFIED 7748 chunks 252.02s (30.74 chunks/s), MAIN INDEX UNCHANGED, seis documentos preparados y almacenados 584/1449/619/2091/636/2369, shared_ids=0 en los seis. Reporte /opt/haystack/benchmark/identifier-stage-v1.json. Índice temporal skynet-hs-identifier-repair-v1, principal 51810. No sustitución aún. Subido `rag/haystack/benchmark/compare-identifier-stage-v1.py` commit dbb366384509a22aed2d407f882fed0e3c627ca4: compara todos los identificadores corregidos por archivo y 12 regresiones V$ROLLSTAT/V$PGA_TARGET_ADVICE/V$SESSION/V$INSTANCE en tres Reference; mismo filtro file_name en ambos índices, BGE-M3 GPU, BM25 TOP1/TOP10, vector TOP10 y unión3+3 ventana±1; guarda resultados ganancias/pérdidas en /opt/haystack/benchmark/identifier-stage-comparison-v1.json. Limitación: estadísticas BM25 globales y grafo ANN difieren entre índice principal y staging, por lo que comparación focal no aísla totalmente normalización; métrica textual no demuestra corrección semántica. Próximo: git pull --ff-only y ejecutar comparativa, revisar regresiones, luego preparar sustitución reversible y revalidación en corpus completo, CPU/Gemma pendientes. No repetir embeddings ni borrar staging.


## 2026-12-06 — comparativa de normalización aprobada; sustitución preparada
Usuario confirma COMPARISON COMPLETED 570 casos 9.14s, MAIN INDEX UNCHANGED. 558 casos identificador/archivo: BM25 TOP1 25→556 (+531,0 pérdidas); TOP10 25→558 (+533,0 pérdidas); vector TOP10 21→341 (+320,0 pérdidas); unión3+3 ventana±1 25→558 (+533,0 pérdidas). Doce regresiones: BM25 TOP1 3→3, TOP10 7→7, vector6→6, unión7→7, cero pérdidas por métrica; cinco regresiones híbridas siguen sin evidencia completa. Reporte /opt/haystack/benchmark/identifier-stage-comparison-v1.json. Métrica exacta lexical y filtros archivo, no certificación semántica ni prueba independiente; diferencias estadísticas BM25/grafo ANN entre staging y main, validar corpus final. Se prepara sustitución reversible con `rag/haystack/benchmark/apply-identifier-repair-v1.py` commit 2d03e39ed3bdd2c98a9960dbc89bb8c657d89bff. Default lectura preflight; --apply solo acceso exclusivo sin ingestión/consultas. Verifica reportes, 570 resultados sin pérdidas, 558/558 unión, conteos main51810/stage7748, IDs sin colisión, hashes, embeddings, state44, guarda rollback gzip /opt/haystack/hs-identifier-repair-v1-rollback.json.gz con originales y checkpoint; crea nuevos IDs, verifica _source completa antes de borrar antiguos, conteo59558 transitorio→51810, actualiza checkpoint; --rollback disponible, no borrar staging ni backup. Si falla --apply no repetir sin inspección. Próximo: git pull --ff-only, ejecutar preflight y luego --apply solo si correcto y mantenimiento exclusivo; verificar resultado, revalidar corpus completo y comparar CPU/GPU, restaurar Gemma. No ejecutado todavía. Mantener pendientes de normalización residual y reproducibilidad del gestor documental.


## 2026-12-06 — reparación de identificadores incorporada al corpus principal
Usuario confirma PREFLIGHT VERIFIED old7748 new7748 unaffected44062 no ID collisions, ROLLBACK SAVED /opt/haystack/hs-identifier-repair-v1-rollback.json.gz, NEW CONTENT VERIFIED BEFORE OLD DELETE y REPAIR COMMITTED — 51810 chunks; staging and rollback preserved. Seis documentos normalizados con 866 ediciones físicas, sustitución exacta por IDs, _source de nuevos verificada contra staging, checkpoint actualizado por script 2d03e39. Corpus44 PDFs/51810 chunks, restantes44062 no escritos. Conservar staging skynet-hs-identifier-repair-v1 y rollback hasta validación final; no borrar aún. Siguiente paso exacto: ejecutar desde /opt/skynet-repo el runner congelado ` /opt/haystack/venv/bin/python -u rag/haystack/benchmark/validation-run-v1.py --label gpu` y después mismo runner `--label cpu --tei-url http://192.168.0.169:6380` (VM254 existente). Comparar resultados por caso/perfil contra GPU pre-reparación /opt/haystack/benchmark/results/validation-v1-gpu-20261206-140639-915665, y CPU vs GPU post-reparación. Métricas candidatas léxicas, no certificación semántica; V087 mantiene regla específica de evaluación para comparabilidad. Pendiente comprobar recuperación de 558 casos exactos en corpus final, integridad final, limpieza autorizada de staging tras validación y conservar rollback hasta backup válido. CPU TEI nativo independiente, restauración Gemma y benchmark integral pendientes. No repetir auditorías ni regeneración de embeddings sin evidencia de defecto.


## 2026-12-06 — validación GPU posterior a normalización
Usuario confirma 500 EVALUATIONS COMPLETED 8.88s, /opt/haystack/benchmark/results/validation-v1-gpu-20261206-151351-369025. F1 69/90,13 partial,8 miss,4544 palabras,p95 retrieval9.57ms instrumentado13.61; F2 74/12/4,7656,9.22/13.92; F3 81/7/2,18534,9.55/20.93; F4 80/9/1,11265,9.91/19.72; F5 67/12/11,4106,9.63/13.19. Todos wrong=0 y 10/10 negativos sin ancla. Frente a GPU original 372/450→371/450: única clasificación modificada V038 F4 EVIDENCE_CANDIDATE→PARTIAL; conservar como regresión pendiente de revisión, no alterar corpus sin evidencia causal. Métricas candidatas no equivalen a fiabilidad semántica. Siguiente paso exacto: ejecutar mismo runner CPU ` /opt/haystack/venv/bin/python -u rag/haystack/benchmark/validation-run-v1.py --label cpu --tei-url http://192.168.0.169:6380` desde /opt/skynet-repo. Comparar CPU/GPU post-reparación por caso/perfil. Pendientes: verificación 558 identificadores en corpus final, integridad final, TEI CPU independiente, limpieza staging con autorización y restauración Gemma. No repetir GPU ni embeddings sin nueva evidencia. Staging y rollback preservados.


## 2026-12-06 — diagnóstico CPU/GPU y nuevo índice coseno
Validación CPU post-reparación /opt/haystack/benchmark/results/validation-v1-cpu-20261206-153111-926964: 500 evaluaciones29.67s, F1 45/90,F2 36,F3 68,F4 60,F5 45; total254/450 frente GPU371/450, todos wrong=0 y negativos sin ancla. P95 instrumentado CPU71.49/68.30/76.60/68.82/68.59ms. Diagnóstico `cpu-gpu-parity-diagnostic-v1.py` commit8609fb4, 24 consultas: cos CPU/GPU min0.99998868 max0.99999344, normas CPU≈1 GPU25.66–27.32, exact cosine TOP10 overlap10/10 en23 consultas,9/10 en una; ANN CPU vs exact0/10 todas, GPU7–10/10, ANN CPU/GPU0 salvo V087 ambas lenguas2/10. GPU repetición10/10 y BM25 estable. TEI ambos1.8.2 sha d7af1fc, CLS, CPU FP32 auto_truncate true, GPU FP16 false. Mapping original embedding knn_vector1024 sin space_type/method, hipótesis fuerte L2 por defecto; no atribuir a calidad CPU. UUID original T6vEpsbIRee5D3B7Jf_S7A. `build-cosine-index-v1.py` commit644bcc3 ejecutado: 51810 vectores almacenados norma23.73076798017412–27.78812163704888, unit_norm0 (descarta mezcla actual de normas unitarias/no unitarias; no inferir por qué difiere de piloto). Copia exacta de IDs/_source verificada, índice separado skynet-hs-multi-cosine-v1 HNSW Faiss cosinesimil, derived_source false, 69.38s, ORIGINAL INDEX UNCHANGED. Reporte /opt/haystack/benchmark/cosine-index-v1.json. No extracción ni embeddings nuevos. Runner `validation-run-v1.py` actualizado commit7bb1cb72094067ed476025445499dfea3ff71b96 únicamente selector --index y nombre/config de resultados, perfiles/métrica/dataset congelados. Próximo: git pull --ff-only; ejecutar runner --label gpu --index skynet-hs-multi-cosine-v1 y luego --label cpu --index skynet-hs-multi-cosine-v1 --tei-url http://192.168.0.169:6380. Comparar cuatro escenarios L2/coseno GPU/CPU por caso y latencia; no asumir equivalencia antes de medir. Cambian métrica, engine/método explícito y almacenamiento de source, por tanto no aislar causalidad exclusivamente métrica; comparar exact cosine y ANN si necesario. Mantener ambos índices y staging/rollback hasta decidir; TEI CPU independiente y Gemma pendientes. No repetir embeddings ni borrar datos.


## 2026-12-06 — equivalencia CPU/GPU confirmada con índice coseno
Usuario confirma ambas baterías completas: GPU /opt/haystack/benchmark/results/validation-v1-cosine-gpu-20261206-153943-011319 11.76s; CPU /opt/haystack/benchmark/results/validation-v1-cosine-cpu-20261206-153957-350535 31.29s. Las 500 clasificaciones por caso/perfil coinciden según salida, F1 71/90,12partial,7miss; F2 73/14/3; F3 81/7/2; F4 80/9/1; F5 67/12/11. Total372/450 ambos frente L2 GPU371 y CPU254 (+118 CPU,26.22 puntos). Cero wrong y 50 negativos sin ancla ambos; no equivalencia de respuestas semánticas ni garantía de IDs/contextos idénticos (F5 avg_words4102 GPU/4103 CPU). GPU P95 instrumentado21.05/19.65/31.26/26.62/16.79ms; CPU66.70/65.54/82.07/70.50/71.25ms. Avg words F1 4554,F2 7737,F3 18578,F4 11227. Decisión propuesta: promover skynet-hs-multi-cosine-v1 como índice de trabajo, CPU TEI habitual y GPU bajo demanda para ingestión, conservar L2 y staging/rollback hasta verificación/backup y limpieza autorizada. Cambio de métrica y método/engine no aislados; evidencia consistente con incompatibilidad de normas L2. No regenerar embeddings. Próximo paso: inventariar servicio CPU TEI nativo (preferir CT256 reutilizando pesos existentes, comprobar binario/flags y recursos antes de instalar; no arrancar CPU en GPU binary sin comprobar backend); mantener VM254 hasta equivalencia de nuevo servicio. Verificar mapping explícito en futuro indexador y seleccionar índice por configuración; 558 identificadores en corpus coseno pendiente de comprobación final. Gemma recuperar perfil S08-3 sin modificarlo tras asegurar CPU independiente. No repetir las baterías ya realizadas salvo cambio de servicio/configuración que lo justifique.


## 2026-12-06 — TEI CPU nativo ONNX validado
CT256 .171 8 cores32GiB, TEI1.8.2 d7af1fc. MKL static build failed hgemm_ with auto-downloaded MKL2020.1; no further MKL attempts. Candle CPU build --no-default-features --features candle,http --locked --root /opt/tei/cpu succeeded 1m54s, source .cargo/config.toml target-cpu=native. CPU service /etc/systemd/system/tei-cpu.service port6381 prometheus9001 FP32 CLS auto-truncate, max_batch_tokens8192, requested max_batch_requests1 overridden by backend. Candle warmup 234s with16384 tokens,117s with8192; validation /opt/haystack/benchmark/results/validation-v1-cosine-cpu-20261206-155827-990580 109.44s 372/450, p95 instrumented242.09/243.24/254.27/256.19/245.32ms. VM254 docker-tei-cpu-1 uses ONNX mapped model.onnx_data, 8 vCPU, RAYON_NUM_THREADS8, MKL_ENABLE_INSTRUCTIONS AVX512_E4, LD_PRELOAD libfakeintel, no Docker-specific resource limits. Native ORT compile --no-default-features --features ort,http --locked --root /opt/tei/ort succeeded, 47MB binary, ldd resolved. Copied entire ONNX directory from VM254 via streamed tar, model.onnx SHA256 f84251230831afb359ab26d9fd37d5936d4d9bb5d1d5410e66442f630f24435b matches; model.onnx_data target SHA256 1eebfb28493f67bba03ce0ef64bfdc7fc5a3bd9d7493f818bb1d78cd798416b4 source hash still to confirm, other files not hash-compared. Service switched to /opt/tei/ort/bin/text-embeddings-router, RAYON_NUM_THREADS=8, backup /opt/tei/tei-cpu-candle.service.bak. Warmup41.12s, effective max_batch_requests8, /info confirms FP32 CLS 8192 input/batch tokens. Validation /opt/haystack/benchmark/results/validation-v1-cosine-cpu-20261206-161803-081729: 500 evaluations37.63s, F1 71/90 12partial7miss,F2 73/14/3,F3 81/7/2,F4 80/9/1,F5 67/12/11; 372/450 total, all classifications match GPU/VM254 according to console, wrong0 and negative no-anchor50. P95 retrieval98.43/83.30/83.69/96.19/83.01ms, instrumented104.07/91.49/101.03/111.08/87.26ms. Avg words4554/7737/18578/11227/4103. 2.91x faster vs Candle, 20.3% longer total than VM254. Recommend freeze ONNX native CPU for query workload; no further speculative optimization. Next: verify original ONNX hashes, enable CPU service and CT256 onboot, confirm health/embedding, stop GPU TEI (not disable/delete), restore Gemma S08-3 CT250, validate combined workload with native CPU, then shut down VM254 safely (retain). No deletion of old indices, staging, rollback or build artifacts until validation/backup and explicit cleanup. Remaining 558 identifier final check and reproducible indexer/cosine configuration pending. No claim semantic answer correctness or identical context IDs. Do not repeat completed benchmarks unnecessarily.


## 2026-12-06 — cierre optimización TEI CPU
Usuario confirma SHA256 original model.onnx_data 1eebfb28493f67bba03ce0ef64bfdc7fc5a3bd9d7493f818bb1d78cd798416b4 idéntico al destino; model.onnx también confirmado previamente. Otros archivos no comparados individualmente. Usuario decide cerrar fase optimización CPU: ONNX nativo CT256 validado 372/450, 37.63s, P95 instrumentado87–111ms. Optimización adicional (afinidad/hilos, bibliotecas, concurrencia, rendimiento bajo carga conjunta) queda prioridad baja, solo tiempo libre o cuello de botella medido. No reabrir MKL ni recompilar por rutina. Pendiente consolidación operativa: enable tei-cpu.service, CT256 onboot1, verificar salud, stop tei-gpu.service, recuperar Gemma S08-3 CT250, smoke conjunto y luego apagar VM254 conservándola. No afirmar ejecutados estos pasos hasta salida del usuario. Mantener rollback, índices y binarios hasta backup/verificación y limpieza explícita.


## 2026-12-06 — Gemma + Haystack: primeros ensayos integrales
CT256 CPU ONNX enabled, onboot1 solicitado sin error, health correcto; GPU TEI detenido, GPU libre10MiB, Gemma S08-3 CT250 restaurado sin cambios, health ok, contexto65536, VRAM15866/16380MiB, host RAM187GiB/86 disponible, swap16KiB. TEI CPU activo12.3G systemd, VM254 todavía conservada. Smoke V1 commit fa176e2: S01 /opt/haystack/benchmark/results/gemma-rag-smoke-v1-20261206-162756-837358, F1 pregunta completa, 118.49ms 6 contextos5152 palabras, cero ORA-01552 confirmado inspección literal; Gemma se abstiene correctamente, 41.97s 48.50t/s. Diagnóstico 07eee64 query-formulation-diagnostic-v1.json: BM25 código solo y código+SYSAUDIT top1, código+descripción inglesa BM25 top1/vector ventana top1 (ancla literal vector top3), pregunta completa BM25 top4/vector fuera top10; F1 excluye evidencia. Smoke V2 commit9f0a2e2 descomposición manual, anclas protegidas, no router general. S01 /opt/haystack/benchmark/results/gemma-rag-smoke-v2-20261206-171801-805125 141.42ms 7 contextos6134 palabras, código correcto causa/acción recuperados, respuesta parcial: explicación fundada, hipótesis restrictiva, una consulta V$UNDOSTAT y otras vistas sin SQL; ningún Database Reference recuperado. 69.15s45.58t/s; citas SQL no auditadas. S02 /opt/haystack/benchmark/results/gemma-rag-smoke-v2-20261206-172048-968052 68.32ms 5 contextos4556 palabras, 19/19 columnas V$ROLLSTAT descritas, inicialmente rehúsa construir SQL porque no aparece literal,71.55s50.47t/s. Reejecución mismos contextos solo aclaración prompt permite razonamiento y SQL de solo lectura sobre vistas/columnas verificadas, archivos S02-prompt-v2-input.json y S02-prompt-v2-response.json; 77.78s54.32t/s, conserva19/19 y construye JOIN V$ROLLNAME/V$ROLLSTAT por USN y CON_ID. Usuario proporciona extracto D1/D4 de Oracle Database Reference E96196-45 2026-09-29 secciones8.181/8.182: las 19 columnas/descripciones coinciden, NAME/USN/CON_ID ambos lados del join documentados según corresponda. Limitación: V$ROLLNAME solo online y DB abierta, inner join puede excluir segmentos; SQL no ejecutado, semántica de join no certificada, una generación por prompt no prueba efecto sistemático. No declarar éxito general Gemma ni retrieval. S03 negativo pendiente; siguiente paso control S03 y/o repetir S01 con evidencias suficientes y prompt revisado, luego planificación automática y evaluación de suficiencia sin hardcode de casos; no modificar corpus, embeddings ni Gemma. Mantener metodología modular, separar recuperación, razonamiento y validación. Pendientes finales 558 identificadores, indexador reproducible, backup/limpieza, VM254 apagado tras validar funcionamiento conjunto y dependencias.


## 2026-12-06 — S03 abstención y criterio de usabilidad
Usuario confirma S03 smoke V2 /opt/haystack/benchmark/results/gemma-rag-smoke-v2-20261206-172737-617246: protected0, queries[], retrieval3.77ms, contexts0, Gemma abstención correcta sin inventar causa/acción ORA-99999 ni afirmar inexistencia global, finish stop,14.28s,50.11t/s. Es control de contexto vacío, no prueba de abstención ante distractores; añadir negativo con contexto relacionado y sin ancla posteriormente. Usuario pregunta explícitamente si tendrá que hilar fino cada pregunta: criterio de aceptación es lenguaje natural coloquial, erratas, logs y abreviaturas, sin intervención manual en recuperación; complejidad interna. Próximo experimento: planificación automática de búsquedas por Gemma, conservar identificadores originales y proteger evidencia exacta, comparar planes con preguntas no vistas y sin hardcode de soluciones, antes de implementar ciclo iterativo. Separar evaluación de plan, recuperación, suficiencia y respuesta. No cambiar modelo, índice ni embeddings. Prompt revisado permite síntesis SQL de solo lectura con elementos verificados; validación general pendiente.


## 2026-12-08 — AR06: cierre experimental y consolidación
Decisión del usuario: consolidar lo probado en Git, aplicar de forma controlada y pasar a regresiones; no prolongar optimización del mismo caso. Gemma S08-3, Haystack, BGE-M3, índice 51810 y RRF permanecen. Sin reranker nuevo (GTE previo 32.339s sin beneficio claro).
- AR06-A/B: seis objetivos, planificación 51.46s, recuperación/síntesis 173.173s; Oracle parcial, PostgreSQL 18 bloqueado por coincidencia exacta de versión.
- RAG-01A/B: candidato aislado /tmp/skynet-rag01/pipeline_wrapper.py, tests 10/10 y 15/15. PostgreSQL >=10 misma rama mayor, Oracle 12/12c -> 12.2, 12.1 sin soporte específico. No desplegado. Antes de promover, proteger consultas específicas de revisiones/parches/CVE y conservar versión solicitada y documental en metadatos visibles.
- RAG-02: búsquedas inglesas e identificadores técnicos mejoran cobertura en casos medidos; inglés solo insuficiente para transacciones. Expansión recupera definiciones V$ROLLSTAT, V$TRANSACTION y ejemplos SQL. No reindexar. Evidencia /tmp/skynet-rag01/retrieval-results.json.
- AR06-C/D: plan autónomo inglés técnico, dos objetivos, 24.24s; recuperación 0.148s, 13 ventanas; hipótesis V$ROLLBACK_SEGMENT sin match, recupera V$ROLLSTAT y V$TRANSACTION. PostgreSQL 18 -> 18.7. Evidencia /tmp/skynet-ar06-c-1o_9t2kd.
- AR06-E/F/G misma evidencia: E 128.95s sin SQL, F 110.02s sin SQL, G 93.58s con dos SELECT documentados (V$ROLLSTAT USN/STATUS/XACTS y V$TRANSACTION XID/STATUS/START_TIME/SES_ADDR), delivery PASS. No ejecutados en Oracle. G separa diagnostic_queries de claims; asignación manual O01 en piloto. Total fases medidas G 117.968s frente AR05 371.12s/14 inferencias; no equivalencia de cobertura demostrada. Omite matiz truncado VACUUM y declaración explícita de revisión 18.7. Validación IDs estructural, no certificación semántica. Evidencia synthesis-e/f/g bajo directorio anterior.
- Consolidación obligatoria: persistir scripts y pruebas reproducibles sin credenciales ni trazas privadas; automatizar entregables del plan y distinguir anclas del usuario de hipótesis; metadatos de versión deterministas; dedup por identidad+contenido y presupuesto nativo; proteger revisiones específicas; regresiones AR01 cinco críticos, follow-ups con nueva recuperación, negativos y consultas nuevas. No desplegar candidato experimental como fiable antes de pasar controles. Mantener servicios estables y rollback.
- Siguiente tras regresiones: integrar SearXNG y contraste web, Open WebUI definitivo, Hermes con controles independientes de seguridad/ejecución y validación. No considerar un prefijo SELECT garantía de solo lectura.
- Pulido posterior: latencia, selección avanzada de contexto, reranking solo ante beneficio medido, investigación multiagente compleja, ampliar corpus y modelos futuros. No repetir este caso por rutina. Trabajo directo usuario/asistente desde consola; sin otros agentes de desarrollo.


## 2026-12-08 — RAG versionado MCP implantado y validado
Commit 88c4ac79d71d9898b915677afc5c81256011e583. CT255 fast-forward confirmado. 17/17 pruebas unitarias PASS, incluyendo ramas PostgreSQL, Oracle 12/12c -> 12.2, versiones no cubiertas y protección conservadora de revisiones explícitas por palabras clave. Backup previo realizado por procedimiento de despliegue. MCP activo actualizado, SHA256 repo/servicio idéntico 196594951de962e1b8fb7b049dc82ff235bcbca48369414dd3c63e5cdb036033. Smoke MCP real 6/6 PASS: PG18 VACUUM FULL ->18.7, Oracle19c ORA-01552 ->19c, Oracle12 rollback ->12.2, Oracle12.1 unavailable_version, PG18.2 security patch unavailable_version, Oracle19c ORA-99999 missing_exact. Cerrar este bloque; no repetir estas pruebas sin cambios. REST estable no modificado. Protección por palabras clave no exhaustiva, revisión semántica general pendiente. Próximo: consolidar AR06 con planificador y entregables autónomos, conservar pregunta original, hipótesis separadas de anclas exigidas, fuentes y metadatos deterministas, presupuesto nativo y validación externa. No desplegar síntesis experimental hasta regresiones.


## 2026-12-08 — AR06 integrado: primer caso nuevo y auditoría documental
Planificador commit 2d0a767, runner f005aa4. Plan /tmp/skynet-ar06-plan-d9qdx46_: dos objetivos Oracle19c, O01 bloqueo de sesiones sql_requested=true, O02 UNDO_RETENTION sql_requested=false, ancla explícita preservada, sin hipótesis nuevas. Runner /tmp/skynet-ar06-run-dx475xna: MCP ambos retrieved, 12 fuentes, ambos delivery_pass, 118.21s recuperación+síntesis (no incluye planificación). Auditoría local: S2 define V$SESSION_BLOCKERS y SID, SESS_SERIAL#, BLOCKER_SID, BLOCKER_SESS_SERIAL#; S6 define V$WAIT_CHAINS y CHAIN_ID más las cuatro columnas anteriores; S4 contiene literalmente SELECT T.SES_ADDR,S.USERNAME,S.MACHINE FROM V$SESSION S,V$TRANSACTION T WHERE T.SES_ADDR=S.SADDR ORDER BY T.SES_ADDR. Tres SELECT respaldados documentalmente, no ejecutados; tercero identifica propietarios de transacciones, no prueba bloqueo por sí solo. Matices pendientes: instancias RAC, BLOCKER_IS_VALID y filas terminales sin bloqueador, máximo 30 blockers por sesión. S7 confirma UNDO_RETENTION segundos, RU19.7, espacio, LOB y riesgo snapshot too old; no se inspeccionaron S8/S9/S12 en esta auditoría. No operaciones de modificación propuestas pese a ejemplos DDL en evidencia. Primer caso nuevo integrado satisfactorio con limitaciones, no certificación general. Congelar candidato para regresiones AR01, no optimizar este caso. Pendiente cobertura autónoma de restricciones y versiones, hipótesis ORA que MCP trata como terminal, continuidad conversacional, revisión semántica y seguridad SQL independiente. Siguiente: recuperar casos críticos y follow-ups del benchmark AR01, ejecutar regresiones sobre candidato antes de promoción a UI; web y Hermes después. Pulido de respuesta y latencia al roadmap.


## 2026-12-08 — AR01 cribado inicial sobre AR06 y corrección de fuga de versión
Una ejecución por familia AR01-01..05: 01 PASS provisional (causa/acción ORA-01552, S1 física 2203-2205), 02 y 03 controles terminales correctos sin síntesis (missing_exact y unavailable_version), 04 FAIL de alcance, 05 PARTIAL (corrige premisa redo pero no explica causa real). Evidencias respectivamente /tmp/skynet-ar06-run-r6hgoljr, qldmpyp5, mx1flu7r, nn_tk6vh, 7wzk07ta (prefijo común). AR01-04 O03/O04 omitían 19c en query pese a conservarlo en version, recuperando 11.2/12.2/19c. También citas inline contradictorias con source_ids. Commit a6b625e incorpora constrain_plan, version_allowed, abstención determinista, validación de referencias inline. CT255 pull confirmado; 12/12 verificaciones de alcance Oracle, O03/O04 corregidos sin inferencia. Replay del plan AR01-04 /tmp/skynet-ar06-run-p2r2_al3: 4/4 objetivos retrieved exclusivamente 19c; O01-O03 delivery_pass, O04 incomplete=true reconoce importancia del primer argumento y versión, sin causa raíz inventada; errores estructurales vacíos. 143.30s recuperación+síntesis frente a 170.91s anteriores, no benchmark de velocidad. Cerrar fuga concreta, no certificar todos los casos ni semántica de extractos no inspeccionados. Pendientes: pruebas negativas de cita contradictoria y abstención renderizada sin inferencia, alcance multi-producto/revisión, seguimiento conversacional con recuperación fresca, seguridad SQL y cobertura semántica; no repetir cribado completo por esta corrección. Próximo AR01-08. Sin modificación de servicios activos.


## 2026-12-08 — Decisión de consolidación C1 (congelar experimentación reactiva)
AR01-08: 598f4e2 conserva contexto de usuario y recupera de nuevo; /tmp/skynet-ar06-run-rzzu31s5 falla síntesis a8192 tokens, repetición S1 y deriva redo. 8cadd41 acota arrays y añade contexto de respuesta previa; /tmp/skynet-ar06-run-6dkk5xwd 6309 tokens JSON válido, 188.54s retrieval+synthesis, O01/O02 delivery_pass estructural, O03 rechazado por citas dobles contradictorias; sin SQL. 9f59b6e/98632d7 orientan entregables SQL y separan anclas del usuario; /tmp/skynet-ar06-run-wyo34itx conserva 19c, O02 sql_requested=true, V$ROLLBACK_SEGMENT missing_hypotheses, salida truncada a8192 pese a límites. Replay exacto dry_multiplier=0.8 en extra_params: 4720 tokens, 110.38s, 28137/28142 input cached, JSON válido y cuatro SELECT; O01 mantiene referencias cruzadas incorrectas, O02 requiere auditoría semántica y omite parte de comprobación ASSM. DRY efectivo por petición no verificado independientemente; no inferir mejora de latencia por caché ni causalidad general. /props confirma b12413, dry sampler en cadena, multiplier0 base1.75 allowed_length2 last_n64, defaults oficiales Gemma preservados.
C1 decisión: congelar infraestructura, corpus, MCP, filtros, perfil global Gemma y baseline AR06. No repetir AR05 AgentTool (14 inferencias/371s y deriva), ni activar offload indiscriminado, ni reabrir embeddings/reranker/fragmentación. Mantener plan estructurado pequeño y recuperación nueva por turno, evidencia y versiones protegidas. Candidato de síntesis: texto natural con una única representación de citas, catálogo determinista, referencias acotadas por objetivo, detección de truncado, abstención ante controles fallidos; DRY 0.8 por petición candidato, no global. Aprovechar AnswerBuilder nativo donde su contrato permita conservar alcance; no sustituir procedencia por una métrica de formato. Reutilizar archivos archivados para comparar con AR06 antes de inferir nuevos planes. No ejecutar SQL. Seguridad SQL semántica, web y UI/Hermes siguen pendientes; SQLGlot/ALCE/MCP externos no son dependencias obligatorias de esta fase. No afirmar certificación semántica por parseo o citas válidas. Aceptación: negativos/versiones, diagnóstico práctico con fuentes verificadas, seguimiento, casos correctos previos, evaluación independiente. Evitar nuevos frameworks y parches por caso. Si C1 no mejora fiabilidad conjunta, detener y decidir cambio de modelo/estrategia con evidencia, no añadir capas indefinidamente.


## 2026-12-08 — C1 suspendido: investigación de posible regresión
C1 019c349: replay de /tmp/skynet-ar06-run-wyo34itx, salida /tmp/skynet-c1-replay-idw_6z6a, 2437 output tokens, 28170 input, 109.2s, cuatro SELECT; O01 referencias fuera de alcance, O02 PASS estructural incompleto por parser de citas agrupadas. f0a3f58 corrige grupos, 8/8 controles confirmados, seis fuentes O02 reconocidas; O01 sigue rechazado. 103f551 agrupa alcance idéntico explícito, 14/14 controles, O01+O02, /tmp/skynet-c1-replay-6nofmk8w, 28666 input/3422 output, 134.53s, tres SELECT; el validador rechaza introducción y encabezado O02, falso negativo de SQL por segmentación; además confusión técnica ASSM/AUM y entregables incompletos. No hay mejora semántica demostrada. No relajar controles para declarar PASS. C1 permanece archivado, sin promoción ni más parches.
Decisión usuario: volver a referencia AR06 integrado f005aa4, artefactos /tmp/skynet-ar06-run-dx475xna, sin revertir MCP ni servicios ni borrar commits. Comparar primero solicitudes/respuestas archivadas del caso satisfactorio, caso follow-up fallido y C1, sin inferencia; distinguir diferencias de pregunta, planificación, evidencia, formato, parámetros e historial. No afirmar regresión causal sin comparación pareada. Siguiente control: misma pregunta y mismas evidencias del caso satisfactorio con candidato actual si procede, conservar baseline exacto y revisar semántica, no solo formato. Mantener correcciones deterministas posteriores de versión/anclas/abstención como avances separados; no cuestionar modelo ni añadir frameworks mientras no se aísle causa. No realizar rollback de producción. Prioridad: diagnóstico de regresión, no optimización de un único caso.
