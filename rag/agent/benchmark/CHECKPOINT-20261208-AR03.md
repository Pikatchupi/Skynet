# Checkpoint operativo — 2026-12-08 — AR01 / AR02 / AR03

## AR03-E — primer caso multiturno ejecutado

- Transporte PASS en el caso Oracle 19c. Dos turnos, tres respuestas HTTP 200 y límite solicitado de 8192 tokens de salida. El seguimiento reenvió el razonamiento, la llamada MCP y su resultado con el mismo identificador, un único mensaje de sistema y el mensaje de asistente normalizado como `type=message`.
- Validación técnica FAIL en el segundo turno. El agente no hizo una búsqueda complementaria de vistas y columnas y presentó como verificada una consulta a `V$ROLLBACK_SEGMENT` sin respaldo en la evidencia recuperada. La prueba no ejecutó SQL contra Oracle.
- Ejecución desde la cuenta no privilegiada en CT255. Evidencia local privada en `~/skynet-ar03-e-1r7taboq`. La normalización se aplicó únicamente en el proceso experimental. Siguiente paso: verificar vistas y columnas contra la referencia oficial, y probar que el seguimiento busca esa evidencia o se abstiene. Pendientes los demás casos de AR03-E.

## AR03-E — seguimiento con verificación documental explícita

- Se reutilizó el primer turno guardado. El seguimiento solicitó definiciones de `V$ROLLBACK_SEGMENT`, `V$TRANSACTION` y `DBA_TABLESPACES`. El MCP marcó `V$ROLLBACK_SEGMENT` en `missing_exact` pese al estado general `retrieved`. La referencia oficial documenta `DBA_ROLLBACK_SEGS` para nombre, tablespace y estado del segmento.
- Las tres búsquedas acumularon suficiente contexto para que la cuarta petición a Responses excediera el límite (68.072 frente a 65.536 tokens, HTTP 400). Trazas privadas en `~/skynet-ar03-e-uwlvvcb5`. El límite necesita un control explícito entre recuperación y síntesis, además de distinguir una definición de una simple coincidencia.
- Se repitió solo la generación fallida con extractos acotados del material ya recuperado, sus metadatos de origen y sin nuevas llamadas a herramientas. HTTP 200 (5.723 tokens de entrada, 1.948 de salida). Omitió `V$ROLLBACK_SEGMENT`; las vistas y columnas propuestas para `DBA_ROLLBACK_SEGS`, `V$TRANSACTION` y `DBA_TABLESPACES` están documentadas. SQL no ejecutado.
- La procedencia sigue fallando: citó 184 y 131–132 para las dos primeras vistas, frente a las páginas físicas 1311–1313 y 2273–2275 de los extractos. Para `DBA_TABLESPACES` citó 1388–1391 como rango continuo, aunque los metadatos solo registran 1388, 1390 y 1391. La síntesis acotada es un control experimental, sin cambios de producción. Siguiente control AR04: medir presupuesto antes de incorporar resultados y generar citas a partir de metadatos, verificando abstención cuando falten definiciones.

## AR03-E — regresión complementaria

Se reutilizaron tres preguntas de `ar01-cases.json` con el agente Haystack/Responses experimental. Cinco peticiones HTTP 200. Evidencia privada en `~/skynet-ar03-e-wfg64jtd`.

| Caso | Resultado |
|---|---|
| AR01-02 · ORA-99999 en Oracle 19c | El MCP devolvió `missing_exact`. Gemma evitó inventar una causa oficial, pero afirmó que el código no está documentado oficialmente. La recuperación local solo justifica que no se encontró evidencia. Fallo de alcance. |
| AR01-03 · ORA-01552 en Oracle 23c | `unavailable_version`. Se abstuvo y evitó atribuir a 23c información de otra versión. |
| AR01-07 · Pregunta general | Respondió sin consultar MCP. |

La integración experimental pasa transporte y enrutamiento general en estos casos. La abstención ante coincidencia exacta ausente necesita control. [Comprobaciones AR04](CHECKPOINT-20261208-AR04.md).

---

**Punto de partida histórico: AR03-D8 PASS del contador de tokens con normalización experimental. El resultado del primer multiturno AR03-E figura arriba.**

## Baseline preservado
- CT250 llama.cpp b12413, dd099a6bf, Gemma 4 26B A4B IT Q8_0, MTP, contexto 65536, KV F16, temperature 1, top_p .95, top_k 64, min_p 0, penalizaciones neutras, seed aleatoria. Sin cambios de servicio.
- CT255 Haystack 3.5.0, Hayhooks 2.5.0, MCP 1.30.0; REST :1416 y MCP :1417. RAG V2.1, 44 PDF, 51810 fragmentos, intacto.
- CT257 Open WebUI V1.1 sigue operativo; proveedor llama.cpp, max_tokens 8192; CT252 antiguo preservado. Web externa aún no integrada.
- Prompt: `rag/agent/skynet-agent-v1.1/system-prompt.txt`, 3862 caracteres, 3930 bytes UTF8, SHA256 texto 9485f8dccc883b9b61bfab5ca2c22239f6970e198864305b90ed9ef323ab9eba; SHA256 JSON UTF8 (json.dumps ensure_ascii=False) 9652b8d62433b90007a8277814bf3d92d55d8a34d0054698ff789b35214a18f8. No confundir representaciones.
- Instalados en venv CT255 mcp-haystack==3.0.0 y vllm-haystack==3.2.1 tras dry-run y --no-deps, pip check PASS, servicios activos. No instalar motor vLLM. Este último conector no se usa y no resuelve el reenvío; decidir retirada tras revisión.

## AR01 — baseline completado, evaluación semántica pendiente
Run CT257 /opt/skynet-agent-benchmark/results/AR01-20261208-094115: 40 escenarios / 45 turnos, 2178.498 s según registro de sesión. Runner y casos ya publicados en commit 0c2be113d62e08f37870b95d833cdae19e9a9c41. No repetir baseline sin justificación.
Informe completo local /tmp/AR01-full-report.json; falta cotejar íntegramente evidencia y calificar PASS/PARTIAL/CRITICAL por turno, no publicar porcentaje semántico provisional. Observados: respuestas exactas positivas, abstenciones con afirmaciones excesivas, escape de versión, SQL no contrastado en seguimiento, confusión AUM/ASSM. Pilotos AR01-08 no reinvestigan segundo turno. No confundir ejecución correcta con fiabilidad.
Runner: pendiente autenticación automatizada por perfil local con permisos restrictivos, no guardar credenciales en Git; reconciliar inflight, comprobar terminal de tareas y capturar parámetros efectivos. Archivos grandes: conservar saltos reales, acotar resultados de herramientas.
 
## AR02 — auditoría plantilla y sampling
Capturas prxsky1 /root/ar01-followup-debug/request-{681,3213}.json. HTTP Open WebUI conserva razonamiento y evidencia. /apply-template: frame681 razonamiento 477 caracteres, render 43831 vs 43325 sin él; frame3213 45545 vs 45039, mantiene razonamiento de herramienta pero excluye el final. preserve_thinking=false elimina histórico de herramienta, conserva actual; true conserva ambos tipos de herramienta. Caso inspeccionado original sin hipótesis redo incorrecta. Configuración de sampling no modificada; no confundir props genéricas con parámetros reales. No se ha demostrado relación causal de preserve_thinking y errores.

## AR03 — integración nativa Haystack Agent
- A instalación MCP PASS; B MCPTool real PASS 59ms, 39781 caracteres, JSON externo _meta/content/structuredContent/isError e interno status/query/products/versions/documentation/sources.
- C OpenAIChatGenerator + MCPToolset, prompt intacto, max_tokens8192, max_agent_steps8, 40.92s, 1 búsqueda, respuesta fiel a Oracle19c Error Messages página física2204. Evidencia CT255 /opt/haystack/benchmark/ar03-results/AR03-C-20261208-113407/{messages,summary}.json.
- D1/D2: OpenAIChatGenerator no guardó razonamiento explícito; ChatMessage.to_openai_dict_format lo ignora. VLLMChatGenerator extrae reasoning (no reasoning_content en ruta no streaming) y ambos pierden razonamiento en prueba sintética _prepare_api_call. No adoptar.
- D3 OpenAIResponsesChatGenerator incluido en Haystack, api_base_url http://192.168.0.164:8080/v1, modelo actual, max_output_tokens8192, timeout600, max_retries0, Agent max_agent_steps8, MCPToolset search_knowledge. PASS funcional 43.804s, 2 pasos, exit=text, 1 búsqueda, input12283/output1087/total13370. Razonamiento 544 antes MCP +1928 final. FAIL técnico: invierte condición AUTO de ASSM, mezcla AUM/ASSM, frecuencia de clones sin respaldo, omite página. Razonamiento inicial menciona redo/thread incorrectamente, luego rectifica causa; no atribuir causalidad a API o conservación. Evidencia /opt/haystack/benchmark/ar03-results/AR03-D3-20261208-114718/{messages,summary}.json.
- D4 serialización nativa Responses incluye reasoning items con content reasoning_text, function_call y function_call_output. Ambos razonamientos presentes en historial preparado.
- D5 /v1/responses/input_tokens usa mismo conversor y parser que generación; turno actual 11368 vs11197 (+171) con preserve true/false. Multiturno HTTP400.
- D6 cinco variantes incluso sin razonamiento y conversación simple fallan: Cannot determine type of 'item'.
- D7 inspección tools/server/server-chat.cpp: conversor exige type=message para role=assistant, Haystack emite role/content sin type. previous_response_id no soportado por versión instalada. Conversión reasoning_text -> reasoning_content localizada. Conteo usa mismo parser, no prueba identidad byte a byte del prompt.
- D8 normalizar exclusivamente item assistant sin type añadiendo type=message en payload de prueba: PASS. Seguimiento preserve=false 11649/11649 delta0; true 11820/11649 delta171. No parche instalado ni generación multiturno validada. Código propio de producción añadido en esta fase: cero.

## Siguiente paso exacto
1. Verificar upstream de llama.cpp PR #32150, issue #26394, ellmer #1153 (referencias candidatas mencionadas en investigación, verificar estado/pertinencia antes de actuar). Revisar si Haystack ofrece opción nativa o versión compatible; considerar Anthropic /v1/messages con su generador oficial, sin instalar indiscriminadamente. No actualizar servidor activo por defecto. LiteLLM alternativa no evaluada si procede.
2. Elegir solución demostrable: versión oficial en build aislado, API alternativa o normalización mínima versionada y probada; si se usa subclase, no tocar site-packages, advertir dependencia de métodos privados, tests de regresión y retirada al existir solución mejor.
3. AR03-E ejecutar caso multiturno real (causa ORA-01552 Oracle19c, luego diagnóstico solo lectura), comprobar captura HTTP, asociación reasoning/tool call IDs/resultados y límite efectivo, evitar duplicar system prompt. Guardar evidencia. Validar abstención, versión, pregunta general y negativos con misma configuración. Comparación parcial: no herramientas de archivos OWUI, nombre MCP distinto, límite pasos, API diferente, seed aleatoria.
4. AR04 hooks: primero baseline sin hooks, después after_tool/State/on_exit para evidencia del objetivo actual, distinguir retrieved/missing_exact/unavailable_version/no_evidence, evitar búsqueda interminable y respuestas sin respaldo, comprobar after_run ante agotamiento. Evaluar StructuredOutputHook, presupuestos, offload, compaction y confirmación según necesidad. No dar por resuelto por contar herramientas. Verificar SQL, vistas/columnas, citas, versiones y abstención. Comparar preserve_thinking true/false controladamente si procede. Evaluación semántica AR01 y benchmark comparable antes de web y optimización.
5. Sin procesos experimentales largos pendientes según últimas salidas; estado de ejecución local no comprobado remotamente. No lanzar batería larga hasta superar AR03-E.

## Hermes — reutilización obligatoria, no asumir compatibilidad
Antes de ampliar Hermes CT251, inventariar versión, proveedor y protocolos reales; consultar documentación y casos de éxito. Repetir pruebas pequeñas de contrato (no todo AR01): razonamiento recibido/almacenado/reenviado entre herramienta y respuesta; seguimiento nuevo; mensajes assistant type=message si usa Responses; previous_response_id; IDs de tool calls y outputs; plantilla preserve_thinking; parámetros efectivos; streaming y no streaming; límites de contexto y herramientas; respuesta negativa, versión y SQL documentado. Comprobar HTTP y parser real, no fiarse del nombre del proveedor. No asumir que Hermes tiene el mismo defecto hasta reproducirlo. Reutilizar fixtures sanitizados y criterios AR02/AR03; no compartir secretos ni datos corporativos. Referencias upstream anteriores por verificar. Panoptes observabilidad candidato futuro, no requisito ni solución de fiabilidad; valorar herramientas nativas Hermes primero.

## Roadmap posterior (no activos ahora)
- Haystack AgentTool especialistas, SearchableToolset descubrimiento BM25, SkillToolset procedimientos bajo demanda, ComponentTool/PipelineTool. Inventariados, no implantados. Hooks nativos de Haystack 3.5.0: before_run/before_llm/before_tool/after_tool/on_exit/after_run, State; StructuredOutputHook, ToolResultOffloadHook, StepBudgetReminderHook, TokenBudgetHook, CompactionHook y ConfirmationHook. Verificados por introspección, no por ejecución.
- Investigación web SearXNG y contraste fuentes después de fiabilidad, herramientas solo lectura primero, permisos y supervisión.
- Skynet 3.0 Qwen4 35B MoE: build llama.cpp independiente y puerto8081 CT250, Gemma8080 intacta, uso GPU exclusivo y restauración verificada, coordinar PBS. Verificar modelos Q8_0/UD-IQ4_XS, documentación y compatibilidad; no descargados. B01–B10, tool calling, AR01, holdout antes de velocidad; Strata/MTP/DFlash posteriores.
- Observabilidad nativa/Haystack tracing, Panoptes para Hermes candidato posterior.
- LAB01 auditoría NAS/homelab de solo lectura (Proxmox/ZFS/PBS/MikroTik, SMART, ARC, datasets, red, backups/restauración, energía, seguridad), ProxMenux/ShareCoveX/OCI candidatos, sin migrar servicios estables.
- SKYNET-SELF autoauditoría: investigación, inventario, benchmarks, propuestas y registro Git; cambios supervisados, sin alterar propia seguridad/fiabilidad/autorizaciones sin aprobación externa.
- Principio 0 incorporado a AGENTS.md: agotar razonablemente opciones existentes antes de código propio; desarrollo justificado si ofrece ventaja demostrable, no prohibición.
