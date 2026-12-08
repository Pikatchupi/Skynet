# AR04 — control de presupuesto y procedencia

## Alcance

Prueba experimental desde la cuenta `codex` en CT255. Reutiliza los dos archivos privados del seguimiento AR03-E, `04-request.json` y `bounded-request.json`. El primero es el historial que desbordó el contexto. El segundo conserva extractos seleccionados y sus metadatos. El replay no consulta el MCP ni ejecuta SQL. El modelo, la configuración de los servicios y los resultados de AR03 se conservan.

## Capacidades nativas comprobadas

- `TokenBudgetHook` de Haystack 3.5.0 detuvo el estado de prueba al alcanzar el consumo acumulado configurado. No mide la próxima solicitud, incluidos los resultados de herramienta recién incorporados. [Token Budget](https://docs.haystack.deepset.ai/docs/token-budget)
- `ToolResultOffloadHook` guardó el resultado real de 66.838 caracteres y dejó un puntero de 145 caracteres con el mismo identificador de llamada. Con vista previa desactivada, el puntero conserva acceso para auditoría, pero el modelo necesita un mecanismo adicional para leer evidencia seleccionada. La prueba ejercitó el hook sobre el estado de Haystack con una captura de herramienta, fuera del ciclo del agente. [Tool Result Offloading](https://docs.haystack.deepset.ai/docs/tool-result-offloading)
- El contador nativo de llama.cpp midió 68.072 tokens de entrada para la solicitud que falló, antes de reservar los 8.192 de salida. El replay controla la suma antes de llamar a generación. [Servidor llama.cpp](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md)

## Contrato de citas

Los identificadores locales de cada salida MCP se convierten en identificadores únicos dentro del replay. Solo se admiten extractos visibles ligados a metadatos válidos. El modelo devuelve identificadores por afirmación. El programa adjunta el archivo y la lista exacta de páginas físicas, incluidos los huecos. Una respuesta con una afirmación sin referencia o con un identificador ajeno al catálogo se rechaza. Esto comprueba la procedencia de la referencia. Validar que el texto sustenta la afirmación sigue requiriendo revisión del extracto.

La primera generación reprodujo un defecto de diseño del contrato: el modelo colocó el SQL dentro del campo libre de carencias. La revisión usa un indicador booleano de evidencia incompleta y un campo SQL dentro de cada afirmación citada. El programa solo presenta ese SQL como texto.

Con el primer esquema revisado, la validación del programa rechazó una carencia escrita como afirmación con una lista vacía. Se añadió `minItems: 1` al esquema y se verificó en el `StructuredOutputHook` instalado: aceptó un ID autorizado, rechazó una lista vacía y rechazó un ID ajeno. La prueba de replay aplica el hook sobre el estado de una respuesta guardada, con cero reintentos, antes de resolver las referencias. [StructuredOutputHook](https://docs.haystack.deepset.ai/reference/hooks-api#structuredoutputhook)

La prueba con un límite artificial de 6.000 tokens se detuvo antes de generar. Se comprobó que la carpeta de esa ejecución carecía de respuesta de generación. Trazas privadas de los controles intermedios: `~/skynet-ar04-8d016unw`, `~/skynet-ar04-fmdyrv56` y `~/skynet-ar04-zm0_1q4r`.

Con el esquema estricto, una generación agotó sus 8.192 tokens de salida sin emitir un mensaje final, aunque Responses informó `completed`. El replay distingue ahora ese caso. Una solicitud posterior con `enable_thinking=false` solo para la síntesis generó cuatro afirmaciones citadas en 333 tokens. El contador anticipó los 5.055 tokens de entrada que informó la generación. Cada cita conservó el archivo y sus páginas físicas, por ejemplo 1388, 1390 y 1391. La consulta de `V$TRANSACTION` cita columnas documentadas, pero la explicación menciona SCN y el SQL no lo selecciona. Transporte y procedencia pasan en este ejemplo. La coherencia técnica sigue pendiente. Trazas: `~/skynet-ar04-sand6pzw` y `~/skynet-ar04-df3hj860`. [Opciones de plantilla de llama.cpp](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md)

## Alcance de la abstención

En el Agente nativo, `after_tool` detuvo los replays de `missing_exact` y `unavailable_version` y `after_run` devolvió una explicación acotada a la documentación local. El replay de `retrieved` con un identificador en `missing_exact` continuó, porque había evidencia alternativa para revisar. La regla se probó para una recuperación en el paso. Queda validar objetivos múltiples y resultados simultáneos antes de considerar una incorporación.

El caso vivo ORA-99999 también pasó con el agente experimental. Gemma hizo una sola petición a Responses para decidir la recuperación. Tras `missing_exact` del MCP, el agente se abstuvo sin otra petición a Gemma. El texto se limitó a que la búsqueda local no recuperó una coincidencia. La versión ausente se verificó contra una respuesta registrada.

## Reproducción

En CT255, con el entorno de Haystack instalado y la traza privada disponible:

```bash
/opt/haystack/venv/bin/python rag/agent/benchmark/ar04-controls-replay.py "$HOME/skynet-ar03-e-uwlvvcb5"
```

Usar `--disable-thinking` para reproducir la variante de síntesis sin razonamiento. Para el replay de abstención, que usa un generador simulado:

```bash
/opt/haystack/venv/bin/python rag/agent/benchmark/ar04-scope-replay.py \
  "$HOME/skynet-ar03-e-wfg64jtd" "$HOME/skynet-ar03-e-uwlvvcb5"
```

Añadir `--live-negative` para comprobar una vez el caso ORA-99999 con Gemma y el MCP de solo lectura.

Continuación: [piloto multiobjetivo AR04](CHECKPOINT-20261208-AR04-MULTI.md) y [evaluación semántica original de AR01](AR01-SEMANTIC-REVIEW.md).

La prueba escribe un directorio privado nuevo bajo `$HOME` e imprime su ruta. Pruebas locales del contrato:

```bash
python3 rag/agent/benchmark/test_ar04_controls.py
```
