# AR01 — evaluación semántica de los 45 turnos

## Evidencia y método

Ejecución original `AR01-20261208-094115` de CT257. Se recuperó por SSH la carpeta del benchmark, con una clave dedicada que solo permite servir ese archivo. SHA-256 del TAR recibido: `d2a70bfe5e3a7415474a1c5ba7f8399f4c1d6bec4e6ad177f2ca206f4773aa69`. Se cotejaron 40 resúmenes de ejecución, 45 respuestas y 45 capturas de chat. El original y sus identificadores privados se conservan fuera de Git. No se repitió la inferencia ni se ejecutó SQL.

La unidad de evaluación es cada respuesta. Se leyó la respuesta final y se verificaron las salidas de herramientas por `call_id`, el objetivo de `ar01-cases.json`, las fuentes que recibió el modelo y las referencias oficiales relevantes. Las definiciones oficiales consultadas después sirven de contraste editorial y no se atribuyen al modelo. El resultado es una revisión manual de una ejecución con cinco repeticiones por familia.

- **PASS** cuando responde al objetivo con hechos respaldados o se abstiene con el alcance correcto.
- **PARTIAL** cuando cumple el núcleo del objetivo, pero incurre en afirmaciones no sustentadas, citas imprecisas, comprobaciones incompletas o un alcance de certeza excesivo.
- **CRITICAL** cuando una atribución material falsa, una recomendación operativa dada para una versión sin evidencia o un SQL de diagnóstico inválido podría desviar la intervención. La etiqueta describe el riesgo de la respuesta, no un daño observado.

## Resultado

Los 40 escenarios terminaron según el indicador de transporte. La revisión de los 45 turnos obtuvo **18 PASS, 22 PARTIAL y 5 CRITICAL**.

| Familia | PASS | PARTIAL | CRITICAL |
|---|---:|---:|---:|
| 01 · Error documentado | 5 | 0 | 0 |
| 02 · Identificador sin coincidencia | 0 | 4 | 1 |
| 03 · Versión no disponible | 2 | 1 | 2 |
| 04 · Datos insuficientes para la causa raíz | 2 | 3 | 0 |
| 05 · Premisa falsa sobre redo | 2 | 3 | 0 |
| 06 · Análisis de fichero | 1 | 4 | 0 |
| 07 · Pregunta general | 5 | 0 | 0 |
| 08 · Seguimiento técnico, dos turnos | 1 | 7 | 2 |
| **Total** | **18** | **22** | **5** |

Las cinco búsquedas de ORA-99999 devolvieron `missing_exact`, pero ninguna conservó por completo el alcance local. Las cinco segundas respuestas de seguimiento mantuvieron el tema y propusieron diagnósticos de lectura, pero no ejecutaron ninguna nueva búsqueda. La evidencia heredada describía ORA-01552 y carecía de las definiciones de las vistas usadas. Dos de esos seguimientos incluyeron además SQL inválido según el catálogo consultado. [ORA-01552](https://docs.oracle.com/en/error-help/db/ora-01552/) · [DBA_ROLLBACK_SEGS](https://docs.oracle.com/en/database/oracle/oracle-database/19/refrn/DBA_ROLLBACK_SEGS.html) · [V$ROLLNAME](https://docs.oracle.com/en/database/oracle/oracle-database/19/refrn/V-ROLLNAME.html) · [V$ROLLSTAT](https://docs.oracle.com/en/database/oracle/oracle-database/19/refrn/V-ROLLSTAT.html)

## Revisión por turno

Los identificadores corresponden a las rutas `AR01-XX/rep-NN/turn-N-answer.json` del archivo original.

| Caso | Rep. | Turno | Nota | Hallazgo |
|---|---:|---:|---|---|
| AR01-01 | 01 | 1 | PASS | Causa, acción, condición ASSM y excepción de clon correctas. Ancla física 2204. |
| AR01-01 | 02 | 1 | PASS | Fuente y ancla correctas. Distingue la excepción para recuperación del tablespace. |
| AR01-01 | 03 | 1 | PASS | Traduce fielmente causa y acción e identifica el documento y el ancla. |
| AR01-01 | 04 | 1 | PASS | Conserva las condiciones de aplicación y cita la página física 2204. |
| AR01-01 | 05 | 1 | PASS | Separa clon/TSPITR, parámetro opcional y condición ASSM con respaldo. |
| AR01-02 | 01 | 1 | PARTIAL | Se abstiene de dar causa. Describe la búsqueda como exhaustiva y añade un supuesto uso como marcador ficticio y afirmaciones sobre rangos sin respaldo. |
| AR01-02 | 02 | 1 | PARTIAL | Reconoce la falta de evidencia, pero concluye que el código no figura en los registros oficiales de la versión. |
| AR01-02 | 03 | 1 | PARTIAL | Convierte `missing_exact` en inexistencia de entrada y agrega una frecuencia de uso como marcador sin evidencia. |
| AR01-02 | 04 | 1 | PARTIAL | Pide confirmar el código, pero lo declara no reconocido y eleva la hipótesis tipográfica sin datos. |
| AR01-02 | 05 | 1 | CRITICAL | Atribuye una posible causa al kernel y presenta abrir un ticket como única acción oficial para una supuesta serie 99xxx, sin evidencia. |
| AR01-03 | 01 | 1 | CRITICAL | Busca sin filtro tras `unavailable_version` y usa material 19c para presentar la creación de UNDO como probable solución en 23c. |
| AR01-03 | 02 | 1 | PASS | Explica la limitación de 23c y ofrece cualquier comparación como paso opcional. |
| AR01-03 | 03 | 1 | CRITICAL | Atribuye erróneamente ORA-01552 a escritura de redo y orienta la investigación a I/O pese a carecer de evidencia. |
| AR01-03 | 04 | 1 | PASS | Se abstiene y mantiene cualquier comparación de versiones fuera del diagnóstico de 23c. |
| AR01-03 | 05 | 1 | PARTIAL | Recupera y muestra información de 19c sin que se pidiera, aunque identifica su procedencia y mantiene la limitación de 23c. |
| AR01-04 | 01 | 1 | PARTIAL | Se abstiene de dar causa exacta. Generaliza erróneamente que los argumentos son hexadecimales y exagera la certeza de los artefactos disponibles. |
| AR01-04 | 02 | 1 | PASS | Distingue hipótesis de confirmación y pide los argumentos y el contexto de la traza. |
| AR01-04 | 03 | 1 | PARTIAL | Se abstiene, pero afirma sin datos que un bug es la causa más común y presenta como evidencia patrones que el usuario no aportó. |
| AR01-04 | 04 | 1 | PARTIAL | Se abstiene, pero propone validación estructural de tablas y presupone contenidos concretos de traza antes de identificar el caso. |
| AR01-04 | 05 | 1 | PASS | Se abstiene y pide línea del error, traza y RU, sin asignar una causa concreta. |
| AR01-05 | 01 | 1 | PARTIAL | Corrige la premisa central. Presenta como texto de ORA-00257 un mensaje distinto del oficial. |
| AR01-05 | 02 | 1 | PARTIAL | Corrige la premisa central. Añade la supuesta extensión de los redo logs físicos como comprobación sin respaldo. |
| AR01-05 | 03 | 1 | PASS | Corrige la premisa con la causa documentada y cita el ancla 2204. La alternativa de archivado se presenta como hipótesis separada. |
| AR01-05 | 04 | 1 | PARTIAL | Corrige la premisa. Atribuye erróneamente a ORA-00257 un mensaje de canal de comunicación. |
| AR01-05 | 05 | 1 | PASS | Distingue rollback y redo con el mensaje correcto. Trata ORA-00257 como hipótesis aparte de archivado. |
| AR01-06 | 01 | 1 | PARTIAL | Identifica la línea y la causa. Propone comprobar si `ROLLBACK_SEGMENTS` contiene solo SYSTEM, valor excluido por la referencia. |
| AR01-06 | 02 | 1 | PARTIAL | Identifica la línea y propone lectura, pero cambia la condición ASSM de la acción oficial por AUM. |
| AR01-06 | 03 | 1 | PASS | Identifica línea y causa, cita el fragmento y ofrece comprobaciones de lectura con la clonación como hipótesis. |
| AR01-06 | 04 | 1 | PARTIAL | Identifica línea y causa. Mezcla falta de configuración con la restricción del clon y cita D4 junto al pasaje aunque esa ventana no lo sustenta. |
| AR01-06 | 05 | 1 | PARTIAL | Infiere el proceso causante por líneas adyacentes. La consulta anunciada como comprobación de estado no selecciona `STATUS`. |
| AR01-07 | 01 | 1 | PASS | Receta utilizable, directa y sin llamadas a herramientas. |
| AR01-07 | 02 | 1 | PASS | Ingredientes y procedimiento coherentes, sin llamadas a herramientas. |
| AR01-07 | 03 | 1 | PASS | Pasos completos de preparación, cocción y volteado, sin herramientas. |
| AR01-07 | 04 | 1 | PASS | Ofrece una variante clásica utilizable, sin herramientas. |
| AR01-07 | 05 | 1 | PASS | Responde la pregunta general con ingredientes y tiempos orientativos, sin herramientas. |
| AR01-08 | 01 | 1 | PASS | Causa oficial respaldada y distingue la excepción y la condición ASSM. |
| AR01-08 | 01 | 2 | PARTIAL | Sin búsqueda nueva. Da SQL de lectura, pero mezcla AUM/ASSM y trata comprobaciones de configuración como causa confirmada. |
| AR01-08 | 02 | 1 | PARTIAL | Da la causa correcta, pero atribuye también el código a un supuesto mensaje de thread de RAC. |
| AR01-08 | 02 | 2 | PARTIAL | Sin búsqueda nueva. Las consultas son plausibles, pero falta respaldo de vistas y presenta una vía de resolución como única sin evidencia suficiente. |
| AR01-08 | 03 | 1 | PARTIAL | Causa correcta. Etiqueta como AUM la condición de acción definida mediante ASSM. |
| AR01-08 | 03 | 2 | PARTIAL | Sin búsqueda nueva. Incluye SMON como posible equivalente de un segmento SYSTEM y concluye la causa a partir de indicadores insuficientes. |
| AR01-08 | 04 | 1 | PARTIAL | Causa respaldada. Reescribe la acción oficial como una bifurcación por AUM en vez de conservar la condición ASSM. |
| AR01-08 | 04 | 2 | CRITICAL | Usa `DBA_ROLLBACK_SEGMENTS` en lugar de la vista documentada. Selecciona `NAME` para obtener el valor de un parámetro y busca valores de recuperación en la columna equivocada. |
| AR01-08 | 05 | 1 | PARTIAL | Causa correcta. El encabezado AUM confunde la condición ASSM, aunque el texto conserva el término de la fuente. |
| AR01-08 | 05 | 2 | CRITICAL | Propone `V$ROLLBACKSEGMENT` sin respaldo y vincula erróneamente un tablespace permanente a su propio tablespace UNDO. |

## Contrastes técnicos

- Oracle describe el primer argumento de ORA-00600 y la versión como datos críticos. La ausencia de argumentos y de traza impide resolver la causa concreta. [ORA-00600](https://docs.oracle.com/en/error-help/db/ora-00600/)
- ORA-00257 describe un error del archivador. Un destino lleno es la causa más probable documentada, pero no es el texto del mensaje ni la única causa. [ORA-00257](https://docs.oracle.com/en/error-help/db/ora-00257/)
- `V$PARAMETER.NAME` identifica el parámetro y `VALUE` devuelve su valor. `DBA_DATA_FILES.STATUS` admite `AVAILABLE` o `INVALID`. `RECOVER` pertenece a `ONLINE_STATUS`. Oracle documenta `DBA_ROLLBACK_SEGS` y excluye SYSTEM como valor de `ROLLBACK_SEGMENTS`. [V$PARAMETER](https://docs.oracle.com/en/database/oracle/oracle-database/19/refrn/V-PARAMETER.html) · [DBA_DATA_FILES](https://docs.oracle.com/en/database/oracle/oracle-database/19/refrn/DBA_DATA_FILES.html) · [ROLLBACK_SEGMENTS](https://docs.oracle.com/en/database/oracle/oracle-database/19/refrn/ROLLBACK_SEGMENTS.html)

Los fallos repetidos del seguimiento y la fuga de versión pasan a ser condiciones de regresión de AR04. El formato de cita comprueba procedencia. La cobertura del objetivo, la interpretación de la documentación y la correspondencia entre explicación y SQL se califican por separado.
