# AR01 - Agent Reliability Benchmark

Fecha: 2026-12-08

## Objetivo

Medir la fiabilidad de Skynet Agent V1.1 antes de incorporar
nuevas herramientas o modificar el modelo y su configuración.

## Bateria

- 8 familias de pruebas.
- 5 repeticiones por familia.
- 40 escenarios y 45 turnos.
- Ejecucion mediante API nativa de Open WebUI.
- Autenticacion real y persistencia de conversaciones.
- Evaluacion semantica posterior.

## Validaciones previas

- System Prompt: 3862 caracteres.
- Hash del prompt: 9652b8d62433b900.
- Function calling nativo.
- Provider llama.cpp.
- Max tokens: 8192.
- MCP search_knowledge operativo.
- Usuarios administrador y normal validados.

## Pilotos

AR01-06:
- Log sintetico de 20000 lineas y 1380037 bytes.
- Error ORA-01552 situado en linea 13427.
- Koldo: 62.2 segundos, integracion PASS, calidad PARTIAL.
- Lorena: 62.2 segundos, integracion PASS,
  calidad pendiente de evaluacion.
- Herramientas: view_file, grep_chat_files, search_knowledge.

AR01-08:
- Koldo: 140.502 + 48.208 segundos.
- Lorena: 38.156 + 36.145 segundos.
- Integracion conversacional PASS.
- Fiabilidad tecnica FAIL.
- SQL no verificado y ausencia de nueva investigacion
  documental en el segundo turno.

## Auditoria de transporte HTTP

Frames 7, 681 y 3213:
- System Prompt integro e identico.
- Esquema de herramientas identico.
- Parametros HTTP sin diferencias observadas.
- Razonamiento presente entre llamadas.
- Evidencia MCP de 38756 caracteres conservada.
- Seis fuentes documentales conservadas.
- Historial y pregunta de seguimiento presentes.

No se observa perdida de informacion en el transporte HTTP.
Pendiente verificar renderizado interno de plantilla llama.cpp.

## Incidencias y mejoras pendientes

1. Generador de logs corregido: saltos de linea literales
   provocaban que grep devolviera el archivo completo.
2. Incorporadas validaciones de integridad del log.
3. Limitar respuestas excesivas de herramientas.
4. Investigar suficiencia de evidencia entre turnos.
5. Evitar SQL y afirmaciones tecnicas no verificadas.
6. Diferenciar causas confirmadas de hipotesis.
7. Investigar configuraciones y soluciones documentadas
   antes de modificar prompts o parametros.

## Siguiente paso

Ejecutar AR01 completo sin modificar el baseline V1.1.
Evaluar resultados antes de incorporar busqueda web.

## Actualización 2026-12-08 — ejecución completada
AR01 completo: 40 escenarios, 45 turnos, ejecución AR01-20261208-094115. La auditoría de plantilla AR02 y las pruebas Haystack AR03 se documentaron en [el checkpoint AR03](CHECKPOINT-20261208-AR03.md). La evaluación semántica se hizo después y figura abajo.

## Revisión semántica completada sobre la ejecución original

Recuperados los 45 turnos de CT257 mediante una clave SSH limitada a exportar el archivo de la ejecución. Resultado manual: 18 PASS, 22 PARTIAL y 5 CRITICAL. Los 40 escenarios completaron el transporte. No se repitió el benchmark. Los cinco seguimientos produjeron SQL sin nueva recuperación, y dos contienen vistas inválidas según el catálogo consultado. [Evaluación y razones por turno](AR01-SEMANTIC-REVIEW.md).
