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
