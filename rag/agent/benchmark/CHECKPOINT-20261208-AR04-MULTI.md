# AR04 — piloto de recuperación simultánea y objetivos separados

## Alcance

Piloto en CT255 con MCP documental y Gemma activos. Usa `Agent` de Haystack 3.5.0 para ejecutar el lote nativo en paralelo y `after_tool` para cerrar la fase de recuperación. El plan de objetivos y consultas se proporciona explícitamente. No se ha evaluado un planificador autónomo. Los resultados se vinculan por el ID de la llamada, incluso si una recuperación termina antes de otra. No se ejecutó SQL ni se cambió la configuración del servicio. [Agent y ejecución de herramientas](https://docs.haystack.deepset.ai/docs/toolinvoker) · [Hooks](https://docs.haystack.deepset.ai/reference/hooks-api)

Cada objetivo conserva su estado de recuperación. Los estados terminales sin fuente se excluyen de la síntesis. Un resultado recuperado con `missing_exact` conserva la bandera de evidencia parcial aunque haya texto relacionado. El esquema restringe cada objetivo a sus propios extractos y el archivo y las páginas se resuelven desde los metadatos. El contador de llama.cpp mide la petición final y reserva la salida antes de generar. Cuando excede el presupuesto, se retiran ventanas completas sin dejar referencias a evidencia eliminada. El piloto conserva al menos una ventana por objetivo o se abstiene si sigue sin caber.

## Resultados

| Prueba | Resultado |
|---|---|
| Lote Oracle con cuatro objetivos | Cuatro invocaciones solapadas en el cliente, con IDs cotejados. Dos resultados recuperados, uno `unavailable_version` (23c) y uno `missing_exact` (ORA-99999). El solapamiento mide las llamadas del cliente. El benchmark no mide el paralelismo interno del servidor MCP. |
| Aislamiento de citas | El `StructuredOutputHook` rechazó una respuesta que intentaba citar S7 (transacciones) para el objetivo de rollback, aun siendo un ID válido para el otro objetivo. Se verificaron definiciones y proyecciones SQL por separado. |
| Presupuesto negativo | Sobre la recuperación ya guardada y con un límite artificial de 6.000 tokens, el piloto redujo las ventanas, midió 4.074 tokens de entrada más una reserva de 5.000 y se abstuvo. Los dos estados de recuperación sin evidencia se preservaron. |
| Lote mixto Oracle/PostgreSQL | Dos invocaciones solapadas. Oracle recuperó texto relacionado y marcó `V$ROLLBACK_SEGMENT` en `missing_exact`. El modelo se abstuvo sin sustituir la vista ni inventar SQL. En PostgreSQL respondió sobre la concurrencia de `VACUUM` normal, omitió el bloqueo de `VACUUM FULL` y marcó la respuesta como completa. El extracto sí incluía ambos hechos. |
| Replay del lote mixto con objetivos separados | Se reutilizaron las dos búsquedas archivadas, sin consultar MCP. Con razonamiento activo, respondió ambos objetivos de PostgreSQL, incluida la necesidad de `ACCESS EXCLUSIVE` para `VACUUM FULL`. Conservó la abstención de Oracle. Cambió la granularidad del plan. La evidencia de PostgreSQL se incluyó bajo los dos objetivos y el coste de entrada subió de 7.783 a 10.544 tokens. [VACUUM](https://www.postgresql.org/docs/18/sql-vacuum.html) |

## Coherencia técnica y comparación de razonamiento

En el primer lote, las dos variantes recibieron los mismos extractos, semilla y reserva de salida, con la diferencia de plantilla en la síntesis. Las dos seleccionaron `SEGMENT_NAME, TABLESPACE_NAME, STATUS` de `DBA_ROLLBACK_SEGS` y `XIDUSN, START_TIME` de `V$TRANSACTION`. Se cotejaron las proyecciones con la pregunta, los extractos y el catálogo de Oracle 19c. El SQL quedó como texto. [DBA_ROLLBACK_SEGS](https://docs.oracle.com/en/database/oracle/oracle-database/19/refrn/DBA_ROLLBACK_SEGS.html) · [V$TRANSACTION](https://docs.oracle.com/en/database/oracle/oracle-database/19/refrn/V-TRANSACTION.html)

Con razonamiento activo hubo dos afirmaciones y dos consultas, en 1.242 tokens de salida. Sin razonamiento hubo siete afirmaciones que repitieron las dos consultas, en 511 tokens de salida. El resultado técnico coincide en este caso acotado y la variante sin razonamiento fue más repetitiva. No se extrapola equivalencia de fiabilidad ni se cambia el perfil. El fallo de cobertura de PostgreSQL muestra que la procedencia correcta y las columnas válidas dejan pendiente la completitud del objetivo.

El evaluador nativo `FaithfulnessEvaluator` es un candidato para revisión futura con un modelo local e independiente y evidencia por afirmación. Su puntuación depende de un juez, y no reemplaza el cotejo de SQL con el catálogo ni la revisión manual de cobertura. El informe de AR01 se calificó sobre los artefactos originales sin enviar trazas a un evaluador externo. [FaithfulnessEvaluator](https://docs.haystack.deepset.ai/docs/faithfulnessevaluator) · [Evaluación semántica AR01](AR01-SEMANTIC-REVIEW.md)

## Reproducción y siguiente hito

`ar04-multiobjective.py` acepta los planes JSON del piloto. `--compare-thinking` compara las dos síntesis sobre una misma recuperación. `--reuse` reenvía exclusivamente consultas presentes en un `retrieval.json` previo. Trazas privadas en CT255:

| Evidencia | Directorio |
|---|---|
| Lote Oracle, comparación de razonamiento | `~/skynet-ar04-multi-d2y535iz` |
| Lote mixto, omisión de cobertura | `~/skynet-ar04-multi-4cs_j2cx` |
| Control negativo de presupuesto | `~/skynet-ar04-multi-1b1gh06f` |
| Replay con objetivos separados | `~/skynet-ar04-multi-sqombbim` |

El siguiente hito es verificar un plan obtenido de preguntas naturales y una comprobación explícita de cobertura por requisito. Reutilizar la evidencia común sin duplicarla en el contexto. Incorporar los fallos de versión y los SQL inválidos de AR01 como regresión comparativa. Mantener el servicio estable intacto.

## Ensayo sin inferencia — evidencia común

El piloto agrupa consultas idénticas antes de invocar MCP y serializa una vez cada extracto compartido, con una lista explícita de fuentes autorizadas en cada objetivo. Sobre la recuperación ya archivada del lote mixto, el cuerpo de evidencia bajó de 39.295 a 28.048 caracteres: tres objetivos y cuatro extractos distintos. El replay de composición conservó las fuentes compartidas de PostgreSQL, aisló las de Oracle y mantuvo la bandera `missing_exact`. En el lote de Oracle, los objetivos de rollback y transacciones siguieron teniendo conjuntos de fuentes disjuntos, y se conservaron los estados terminales. Auditoría privada en CT255: `~/skynet-ar04-offline.IeZ46B3w/offline-audit.json`.

No se consultó MCP, no se invocó Gemma y no se repitió AR01. Esta medición es de caracteres del cuerpo y no certifica el ahorro exacto en tokens ni el comportamiento de la síntesis con el nuevo formato. El siguiente ensayo con generación deberá comprobar cobertura, fuga de versión y coherencia de las proyecciones SQL con los casos candidatos del [informe AR01](AR01-SEMANTIC-REVIEW.md).
