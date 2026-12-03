# Hoja de ruta Skynet
Actualización: 2026-12-02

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
