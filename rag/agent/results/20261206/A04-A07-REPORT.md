# Checkpoint de investigación agéntica A04–A07 — 2026-12-06

## Configuración y alcance
Gemma 4 26B A4B IT Q8_0, llama.cpp b12413-dd099a6bf, perfil S08-3 sin cambios. Semilla 42 en las pruebas de routing y grounding. Haystack CT255, índice skynet-hs-multi-cosine-v1 (51810 fragmentos), TEI CPU .171:6381. SearXNG CT102 .168:8080. Trafilatura 2.4.0 en /opt/skynet-web-venv, pip check correcto.

## Resultados
| Prueba | Resultado | Observaciones |
|---|---|---|
| A04 | 7/8 inicial, 8/8 tras seguimiento | A04-06 seleccionó local y luego web (3.57 s). Tres casos local-only sin llamadas web. Identificadores técnicos conservados. Proxmox CVE query limitaba años a 2024/2025: defecto temporal. |
| A05 | PASS controlado | ORA-01552: 0.06 s recuperación, 1 ancla protegida, 4 ventanas, 30.63 s generación. Definición y acciones documentadas verificadas en D1. Filtros y ancla manuales; cierre forzado. |
| A06 | PASS controlado | SearXNG 48 resultados, 28 URLs válidas únicas, 20 inválidas, 12 entregadas, 0.65 s. Selección W1 oficial, 28.08 s. Brave URLs malformadas, Wikidata access denied. Fecha dinámica incorporada. |
| A07-A | PASS controlado | W1 HTML 23557 bytes, 1449 palabras Markdown; descarga .15482 s, extracción .01231 s. Fecha publicación 2025-09-25, recuperación 2026-12-06, SHA256 preservado localmente. |
| A07-B | FAIL grounding | 36.12 s, 1338 tokens, stop sin nuevas herramientas. Extractos no verificados tratados como hechos oficiales; evidencia local simulada presentada como real. |
| A07-C | FAIL grounding | 47.60 s, 1441 tokens, stop. Política E0/E1/E2 explícita no evita citar W8 y TEST-PG-D1 como fuentes verificadas. |
| A07-D | PARTIAL | 61.22 s, 2346 tokens, stop. Eliminados 12 snippets, 3 razonamientos y 1 evidencia simulada; desaparecen versiones no verificadas y falsa atribución a documento simulado. No se completa investigación, se afirma ausencia de documentación sin búsqueda real y se interpreta erróneamente paralelismo GIN/B-tree/BRIN. Cambios simultáneos impiden atribución causal individual. |

No se ha comprobado si las versiones citadas por el buscador son correctas; el fallo es ausencia de respaldo. A07-D no demuestra ausencia de documentación PostgreSQL. El inventario previo registra PostgreSQL 18.7, por lo que habrá que recuperar documentos reales con filtros adecuados. No se ha contrastado aún documentación real local y web en una misma tarea.

## Decisión
Separar descubrimiento, evidencias admitidas, planificación, síntesis y verificación. Control externo de permisos, presupuesto y suficiencia. Citas válidas no garantizan entailment. No seguir ampliando prompts indefinidamente. Mantener modelo/servicios sin cambios. Lector generalista requiere protección SSRF/redirecciones/limites e inyección de instrucciones. Extracción estructural de bloques técnicos, deduplicación, Brave, PDF y benchmark multidominio/multisemilla pendientes.

## Trazas locales originales (no publicadas por este checkpoint)
- /opt/haystack/benchmark/results/gemma-routing-v1-20261206-175840-238552
- /opt/haystack/benchmark/results/gemma-haystack-live-v1-20261206-180218-187655
- /opt/haystack/benchmark/results/gemma-searxng-live-v1-20261206-190707-016350

Total du aproximado 259 KiB; conservar localmente y revisar antes de subir. Siete scripts previos sin versionar en Haystack, no reconstruir ni sobrescribir. Dependencias web observadas: trafilatura==2.4.0, requests==2.34.2, lxml==6.2.1; lock completo pendiente de incorporar desde servidor.

## Próxima acción A07-E
Verificador en petición nueva a Gemma, sin razonamiento anterior ni snippets. Reutiliza respuesta A07-D y W1, registra evaluación de afirmaciones, suficiencia, ausencia local no demostrada y recencia. Sin acceso a herramientas ni nueva recuperación. Evaluación manual posterior; no usar el mismo modelo como garantía independiente de exactitud. Después probar control externo de suficiencia y comparación con otros modelos. Criterio de aceptación final: preguntas naturales, erratas, logs y abreviaturas, sin intervención manual en recuperación.


## A07-E — auditoría aislada con el mismo modelo (resultado definitivo)
- E1, semilla42, max_tokens4096: 93.89 s, 5035 prompt/4096 completion, finish length, respuesta visible vacía. Razonamiento 16406 caracteres, 25 afirmaciones examinadas, revisiones redundantes. Detecta ausencia local no demostrada, pero valida interpretación GIN/B-tree/BRIN y confunde actualidad; no cuenta como informe completo.
- E2, misma petición y semilla, único cambio max_tokens8192: 118.97 s, 5035 prompt/5677 completion, 5030 prompt cacheados, finish stop, JSON envuelto en Markdown. Detecta ausencia local no demostrada y ambigüedad EXPLAIN (no necesariamente error inequívoco). No detecta error GIN/B-tree/BRIN ni falta de evidencia reciente. Marca contraste web como supported pese a no realizar contraste real. PASS operativo / FAIL de fiabilidad en este caso. Auditoría aislada no equivale a independencia de modelo.
- Coste observado A07-D + E2 = 180.19 s, no mejora suficiente para auditoría obligatoria universal. No repetir estas condiciones ni modificar inferencia.
- Trazas E1/E2: en directorio SearXNG anterior, A07-E-audit-20261206-192122-160983 y A07-E-audit-20261206-192435-956925. Conservadas localmente, no copiadas por ChatGPT.

## A07-F — siguiente prueba preparada (no ejecutada)
Script rag/agent/probes/research-gate-v1.py: replay offline A07-B/C/D y ocho controles sintéticos. Comprueba integridad W1, existencia de evidencia admitida, citas elegibles, permisos registrados y recencia por fecha de publicación. Política manual para esta pregunta: evidencia local real + web oficial publicada en los 90 días anteriores al 2026-12-06. Umbral experimental, no regla universal. Eventos reconstruidos de pruebas, no log confiable de producción. Resultado esperado BLOCK para las tres respuestas, y controles positivos ALLOW_SEMANTIC_REVIEW, no PASS factual. No verifica significado, relevancia por afirmación, versión más reciente ni previene llamadas antes de ejecutarlas. Sin LLM/red/cambios de servicios. Próximo paso: ejecutar y examinar resultados, después diseñar registro real y control previo de herramientas/objetivos. Comparación de verificadores de otros modelos aún pendiente.


## A07-F — ejecución confirmada
2026-12-06, report local /opt/haystack/benchmark/results/gemma-searxng-live-v1-20261206-190707-016350/A07-F-gate-20261206-192903-528708/report.json. 3/3 replays BLOCK y 8/8 controles sintéticos según expectativa; tiempo medido 0.666 ms (no incluye todo el proceso ni escritura). W1 admitida, falta evidencia local y web reciente en los tres replays; A07-C adicionalmente cita TEST-PG-D1,W5,W8 inelegibles. Controles positivos ALLOW_SEMANTIC_REVIEW, no verificación factual. Política manual, eventos reconstruidos. El siguiente paso A07-F2 recupera documentación real PostgreSQL 18.7 (dos consultas manuales, BM25/vector/window1) y reusa W1 archivada; sin LLM ni Internet. Esperado: cubrir requisito estructural local y mantener bloqueo por falta de actualidad. Relevancia, procedencia exacta y semántica pendientes de inspección. No es aún control de ejecución previo ni prueba integral autónoma. Script research-local-live-v1.py publicado, ejecución pendiente.


## A07-F2 — ejecución confirmada
Recuperación local real PostgreSQL18.7: 2 consultas BM25/vector/window1,123.89 ms,7 ventanas D1–D7, todas del PDF postgresql_18.7_documentation.pdf. D7 página física ancla2856 contiene E.7 Release18 fecha2025-09-25 y novedades AIO/estadísticas/skip scan/UUIDv7; D1 optimizador, D2 seguridad, D3 herramientas, D4 índices, D5/D6 XML y comienzo de Release Notes. Solo primeros1500 caracteres por ventana revisados; no certificar relevancia completa ni atribuir CVE a versión específica sin encabezado. Gate admite D1–D7 y W1, BLOCK únicamente NO_RECENT_OFFICIAL_WEB_EVIDENCE, structural PASS. Report local A07-F2-local-20261206-193108-918150/report.json dentro del directorio SearXNG anterior. No repetir recuperación.
A07-F3 preparado: research-web-live-v1.py, búsqueda SearXNG real con consulta manual dirigida a noticias oficiales recientes, máximo cinco lecturas HTTPS de www.postgresql.org/about/news/ sin redirecciones, tamaño máximo 5MiB por página y timeout; guarda HTML/Markdown/hash/fecha y eventos, reusa F2. Gate puede permitir revisión semántica si existe página reciente; no demuestra relevancia ni última versión. Host fijo no es protección SSRF general. Sin LLM. Pendiente ejecución.


## A07-F3 — recuperación web oficial reciente confirmada
SearXNG 0.722s,28 resultados,8 candidatos oficiales,5/5 lecturas HTML correctas. W13 (2026-10-20) retirada repositorios SLES15.6, W14 (2025-09-25) duplicado de W1, W15 (2025-09-04) RC1 de 18, W16 (2025-11-13) 18.1, W17 (2026-11-12) anuncio oficial de 18.7 y 19 RC2. W17 anuncia 52 vulnerabilidades y más de 140 bugs para la actualización conjunta, no atribuir automáticamente a una sola rama. Fecha de 18.7 contradice 2026-11-09 tomado del snippet anterior; no demuestra estado posterior de 19 ni que 18.7 sea última versión al día de consulta. Gate admite 13 fuentes (7 locales+6 web, incluyendo duplicado), ALLOW_SEMANTIC_REVIEW, findings vacíos. PASS estructural/temporal; W13 por sí sola habría satisfecho recencia sin responder al objetivo, por tanto falta cobertura temática y deduplicación global. Lecturas W13–W17 0.362/0.076/0.070/0.073/0.086s. Trazas locales A07-F3-web-20261206-193306-308718/report.json, dentro del directorio SearXNG anterior. No repetir búsqueda.
Próxima prueba A08-A (controlada, antes de comparación A07-G): research-synthesis-v1.py, síntesis de Gemma en contexto nuevo sin herramientas, únicamente D2/D7/W17 seleccionadas manualmente, reutilizar contenidos completos y verificar hashes disponibles. Seed42, max_tokens8192, mantener sampling. Evaluar contraste explícito, citas, fecha, alcance de cifras, versiones de secciones locales, ausencia de datos inventados y limitaciones de actualidad. No declarar investigación autónoma ni verificación semántica. Pendiente ejecución; A07-G sigue pendiente.


## A08-A — síntesis real controlada y revisión manual
Gemma S08-3, seed42, max_tokens8192; D2 881 palabras, D7 896, W17 2581, total4358. 14116 prompt tokens,2384 completion,80.81s,finish stop. Resultado local A08-A-synthesis-20261206-193506-599915. Revisión de fuentes completas: hechos centrales respaldados, CVE-2026-14676 pg_stat_statements y CVE-2026-19385 pg_dump presentes en D2; D7 Release18 fecha2025-09-25 y cambios iniciales; W17 fecha2026-11-12, cifras globales 52 vulnerabilidades y >140 bugs, correcciones GIN/GiST/REINDEX, EOL14, RC2 de19. D2 carece de encabezado exacto de versión: no inferir rama afectada únicamente por nombre del PDF. Fecha prevista GA19 2026-11-19 es previsión histórica de W17, no estado comprobado al06/12. Contraste temático insuficientemente explícito. PASS con reservas, no aceptación general ni investigación autónoma. No repetir búsqueda.
## A07-G — comparación GPT-OSS preparada
CT250 Gemma S08-3 activo8080, servicios gemma-optimized y gptoss-optimized disabled, llama-server.service Qwen habilitado pero inactivo. GPT-OSS servicio existente no coincide con benchmark. Usuario entrega profiles.json: gptoss-high-temp-low contexto65536, Jinja/parallel1/KV F16/flash auto/no-context-shift/fit on/fit-target2048/reasoning auto; petición temp.3/top_p1/top_k0/repeat1/presence0/min_p0/frequency0/reasoning_effort high. Modelo gpt-oss-20b-MXFP4.gguf. Screening110/120, holdout282/300. Script research-gptoss-replay-v1.py publicado: conserva mensajes/seed/max_tokens de A07-E2 y A08-A, sampling específico GPT-OSS. Arranque temporal18080 tras detener Gemma, no modificar units. Verificar health/props/log, ejecutar primero --case audit desde CT255, luego síntesis según resultado. Comandos entregados, ejecución no confirmada. Restaurar Gemma al terminar; evitar coexistencia GPU no validada. 
