# Reinicio de diseño del conocimiento local — 2026-12-13

## Decisión
El usuario pide arqueo y comenzar de cero en diseño, no borrar corpus ni instalaciones. Hermes es el único agente/orquestador; B15-D y búsqueda web Forage/Chromium congelados. Priorizar herramientas nativas, sin nuevo controlador, sin parches ni adaptadores propios, sin reindexación masiva ni nuevos modelos de respuesta. Una alternativa solo se incorpora si supera evidencia de pruebas comparables. No ejecución autónoma de cambios, no acceso a producción.

## Inventario histórico (no estado en vivo)
CT255 Haystack 3.5.0, OpenSearch 3.10.1, Hayhooks 2.5.0, REST 1416, MCP 1417 /mcp/; /opt/haystack/library 44 PDF, 42273 páginas, multi-v1 50282 chunks y V2.1 51810. BGE-M3 1024d y BGE-reranker-v2-m3, TEI CT256 (estado actual por verificar). RAGFlow VM254 y Open WebUI RAG aparcados como referencias. MCP skynet-knowledge con search_knowledge ya funcionó en Hermes default 11/12; no presumir habilitado en research. Los wrappers previos AR27-29 siguen como histórico/baseline, no nuevo agente. Fuentes: ROADMAP.md, CURRENT_STATE.md, rag/haystack/README.md, web runbook; últimos probes del 11/12, artefactos crudos aún en laboratorio.
 
## Fallos y controles históricos
- R14 tokenizer técnico NFKC/casefold; preservar símbolos y scope exacto. Open WebUI R19/R20 corte multipágina; HS-A BM25+SentenceWindowRetriever ±1 recuperó ORA-01552 y V$ROLLSTAT completos en dos casos, 25/8ms; no generalizar. RAGFlow no superó esas pruebas.
- Mass screen 12000 evaluaciones/40 entradas/300 perfiles: unión compacta U-OO-B3-V3-W1 38/40, 4609 palabras; máxima U-EO-B10-V5-W2 40/40, 17608 palabras; métricas de subcadenas, no aceptación semántica. No repetir barrido. 
- AR01 45 turnos, 18 PASS/22 PARTIAL/5 CRITICAL, seguimiento sin recuperación fresca, versiones/identificadores incorrectos. AR04 guardas contexto/citas/abstención útiles; no recrear controlador. AR07/AR10/AR11 evidencia correcta pero síntesis altera condición UNDO_TABLESPACE; FaithfulnessEvaluator 148s, score .7, omisiones, no gate universal. AR17–20 selección literal y ventanas reparan límites pero no ranking. AR25 dirigido 10/10 acumulado (7 SQL + 3 abstenciones) no autónomo. AR28/29 TOC/selección pierde VACUUM FULL aunque evidencia exista; planificadores y reglas especiales acumulan deuda. H01–H03 Gemma con Hermes MCP: transporte probado, diagnóstico falla; spillover 39191 bytes en H02, vistas inventadas pese a causa correcta. 
- Últimos probes 11/12: mcp-rerank-probe-v1 BGE media 5.489 s, distractores; mcp-passage-probe-v1 ORA-01552 899 chars (-97.6%), V$ROLLSTAT truncado y diagnóstico insuficiente; mcp-highlight-probe-v1 OpenSearch 3–48ms, omitió Action, contenido técnico igual a normal en ese ensayo. No imponer compresión ni rerank. EXIT experimental, resultado final no recuperado; no presentar como ganador. 
- Separar transporte, recuperación, cobertura de evidencia, versión y semántica/SQL. Validación SQL real en laboratorio aislado posterior, no otro modelo por defecto.

## Escalera de candidatos (menor complejidad primero)
K00 inventario real de CT251/255/256 y catálogo MCP, no modificaciones. Confirmar configuración web permanente (sin mostrar secretos).
K01 Hermes nativo read_file con PDF de texto, search_files con ripgrep (texto/filenames, no asumir búsqueda de contenido PDF binario), lectura paginada offset/limit. Probar copia pequeña de documentos públicos y, si hace falta, texto extraído existente con páginas conservadas. No montar corpus completo ni habilitar file/terminal amplio en producción; toolset file incluye escritura, limitar acceso de laboratorio y no presentar prompt como aislamiento. PDF escaneado/OCR potencial remoto, verificar antes de enviar documentación privada. Fuente exacta commit 2e0157dd9307 tools/file_tools.py y tools/toolsets.py.
K02 MCP existente Hayhooks search_knowledge con Qwen4/Hermes research: mismo índice, sin nuevo wrapper. Capturar schema, payload y tamaños/citas; observar si necesita segunda búsqueda o lectura. Primero smoke sin LLM, luego mismo modelo en casos comparables. Buscar + recuperar sección original bajo demanda es hipótesis, no afirmar que existen herramientas de lectura por ID hasta listar los 3 tools. No activar herramientas ajenas ni duplicar agente.
K03 si K01/K02 muestran fallo específico: evaluar configuración estándar BM25/embeddings, filtros, SentenceWindowRetriever, DocumentJoiner/MultiRetriever de Haystack 3.5 y Hayhooks YAML/MCP; no retocar todo. QMD alternativa oficial skill opcional incluida en commit Hermes, CLI/MCP local BM25/vector/rerank, colección y metadata según versión actual, orientado Markdown/texto, requiere Node >=22 y modelos propios de recuperación; coste conversión PDF, trazabilidad páginas, recursos y nueva indexación. Solo piloto pequeño si aporta ventaja, no migrar por novedad. No instalar ahora.
K04 integración de búsqueda local + Forage y navegador, verificar prioridad local / contraste público cuando insuficiente o se solicita actualidad; no transferir secretos/logs a web. Aceptación separada.
K05 verificación objetiva de SQL/comandos en laboratorios versionados y aislados. No ejecución en producción.

## Casos discriminantes
ORA-01552 Oracle19c causa+acción completas; V$ROLLSTAT USN/RSSIZE/XACTS/WRITES cruzando páginas; VACUUM vs VACUUM FULL versión PG del corpus; ORA-99999 exactitud ausente (no declarar inexistencia universal); versión no disponible y Data Pump Utilities no presente históricamente; seguimiento con nueva consulta de esquema; pregunta general sin herramientas. Añadir holdout nuevo antes de promover. Usar corpus actual confirmado; criterios de página/archivo/versión y cobertura, no score de subcadenas como respuesta correcta. Medir llamadas, chars/tokens, tiempo y errores de herramientas; no certificar SQL sin ejecución.

## Referencias oficiales
- https://github.com/NousResearch/hermes-agent/blob/2e0157dd9307/tools/file_tools.py
- https://github.com/NousResearch/hermes-agent/blob/2e0157dd9307/tools/toolsets.py
- https://github.com/NousResearch/hermes-agent/blob/2e0157dd9307/website/docs/user-guide/skills/optional/research/research-qmd.md
- https://deepset-ai.github.io/hayhooks/features/mcp-support/
- https://docs.haystack.deepset.ai/docs/sentencewindowretriever
- https://docs.haystack.deepset.ai/docs/3.5/multiretriever
- https://github.com/tobi/qmd
- https://docs.opensearch.org/3.10/search-plugins/searching-data/highlight/

No servicios ni índices modificados desde esta revisión; acceso host no disponible. Pendiente salida K00. No ejecutar nuevas inferencias hasta inventario y elección de prueba mínima.
