# Hoja de ruta Skynet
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
