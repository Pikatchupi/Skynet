# Skynet Tecnico V2.1

Fecha: 2026-12-07.
Estado: operativo supervisado mediante API.
Integracion final Open WebUI pendiente.

## Arquitectura

- CT250: Gemma 4 26B A4B IT Q8_0.
- CT255: Haystack 3.5.0, Hayhooks 2.5.0, OpenSearch.
- CT256: TEI BGE-M3.
- CT257: Open WebUI activo.
- CT252: antigua interfaz, apagada y conservada.
- CT251: Hermes.
- CT102: SearXNG.
- Indice: skynet-hs-multi-metaembed-v1.
- Corpus: 44 PDF, 51810 fragmentos.
- API: http://192.168.0.170:1416/v1.
- Modelo: skynet-tecnico-v2.1.

## Validacion

- Tests unitarios: 30/30.
- Despliegue: 3/3 pipelines.
- F01: PASS. Solaris inferido, 5 evidencias adicionales.
- F02: PASS con reservas. ORA-01552 correcto.
- F03: PASS contextual, diagnostico parcial.
- F04: PASS. Abstencion ante ORA-99999.
- F05: PASS. Version no disponible.
- F06: PASS. GENERAL sin contaminacion documental.
- Conectividad CT257 hacia Hayhooks: OK.
- SHA256 del wrapper local y desplegado identicos.

## Benchmark V2

100 consultas: 90 positivas y 10 negativas.
BASE: 69 candidatos, 9 parciales, 12 fallos.
EXPLICIT: 72 candidatos, 15 parciales, 3 fallos.
10 controles negativos sin ancla recuperada.

Traduccion inglesa retrospectiva combinada:
80 candidatos, 9 parciales, 1 fallo.
No constituye resultado automatico V2.1.
No equivale a certificacion semantica universal.

## Incidencias resueltas

- Importacion concurrente durante arranque Hayhooks.
- Doble escapado del clasificador.
- Perdida de contexto conversacional.
- Contaminacion documental de consultas generales.
- Metadatos de procedencia incompletos.

## Configuracion de despliegue

HAYHOOKS_STARTUP_DEPLOY_STRATEGY=sequential
HAYHOOKS_RUNTIME_DEPLOY_ENABLED=false

Wrapper desplegado:
 /opt/haystack/pipelines/skynet-tecnico-v2.1/pipeline_wrapper.py

SHA256:
ae8b72a15b7df6f1e9e322f0ded73dcda1f001bbb8bf6006206b313f711bf0d1

V1 y V2 conservados como respaldo.
Rollback: seleccionar skynet-tecnico-v2.

## Limitaciones

- Referencias generadas por LLM no garantizadas.
- Diagnostico SQL completo no garantizado.
- Recuperacion multilingue mejorable.
- Posibles etiquetas duplicadas bajo presupuesto.
- GENERAL realiza todavia recuperacion inicial.
- Conteo de corpus fijo durante setup.
- Cancelacion de streaming pendiente.
- Autenticacion y trazabilidad pendientes de revision.
- Investigacion web autonoma no integrada.
- Uso supervisado, inicialmente de solo lectura.

## Evidencias

rag/haystack/hayhooks/evidence/20261207-v21/

Mantener resultados originales separados de correcciones.
Los logs brutos permanecen disponibles localmente.

## Siguiente accion

Configurar conexion Hayhooks en Open WebUI CT257.
Mantener perfiles Chat y Tecnico independientes.
Verificar conversacion real y persistencia del chat.
Confirmar commit y push.
Continuar despues con investigacion web y agentes.
