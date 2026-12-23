# Protocolo anti-Dory
Al retomar cualquier proyecto técnico, leer primero PROJECTS.md y, para Skynet, CURRENT_STATE.md y ROADMAP.md. La última evidencia verificable prevalece sobre recuerdos antiguos. No volver a listar tareas completadas como pendientes sin reapertura explícita o nueva evidencia. Distinguir propuesta, ejecución, validación y cierre. Actualizar el registro central y los documentos afectados tras cada hito, con fecha, resultado y siguiente paso. No repetir pruebas ya completadas sin motivo. Mantener metodología de investigación de ROADMAP.md. Comandos agrupados para comprobaciones seguras, una acción por vez si hay riesgo; proporcionar scripts completos cuando se soliciten. Nunca guardar contraseñas, tokens ni datos corporativos sensibles. Si no se puede acceder a GitHub, indicar la limitación; no inventar estado ni afirmar que se guardó algo. Al cerrar una sesión, reconciliar estados y pendientes. El registro no implica consulta automática garantizada en todos los chats.

## Principio 0 — Conocer antes de desarrollar (2026-12-08)
Antes de escribir código propio, investigar y agotar razonablemente las capacidades nativas, configuraciones, extensiones oficiales y soluciones existentes: documentación de las versiones instaladas, código cuando sea necesario, incidencias upstream y casos de éxito reproducibles. Verificar sobre hardware y versiones reales. El desarrollo propio no está prohibido ni necesariamente es inferior: está justificado si cubre necesidades no satisfechas o demuestra ventajas de fiabilidad, funcionalidad, rendimiento, seguridad o mantenibilidad. Documentar comparación y decisión; versionar, probar y minimizar dependencias internas de terceros; evitar parches in-place y forks innecesarios. Evaluar regresiones antes de actualizar y facilitar sustitución por soluciones mejores. Aplicar a toda la infraestructura, incluido Hermes. Mantener fiabilidad antes de velocidad; no confundir éxito de integración con exactitud técnica. No alterar servicios estables sin justificación y procedimiento de recuperación.

## Mandatory infrastructure access policy

Before provisioning or modifying infrastructure, read:

    clean-install/infrastructure/ACCESS-POLICY.md

Apply its approved access baseline to every new Linux container.
Container delivery requires verified access, permissions, network
registration, inventory and functional acceptance.

This policy does not grant additional operational authorization.
Do not bypass approval requirements or expand your own privileges.
