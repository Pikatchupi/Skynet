# SKY-HERMES-REASON01 — control de razonamiento
2026-12-17. Campaña cerrada. Se mantiene la configuración anterior; no se acepta el candidato 4096.
## Configuración y evidencia de código
Hermes 1.0.5 e84079c39520, Basalt-Ada 0.8.0-ada.1, Qwen4 NVFP4 DFlash2.
- agent.reasoning_effort: low. Documentado y referenciado en código; CLI config get advierte clave no reconocida, no demuestra que se ignore ni que llegue al wire.
- providers.basalt-b15d.extra_body.reasoning_budget_tokens: 16384. Código agent_init resuelve por proveedor, URL y modelo, fusiona extra_body con request_overrides. Las tareas auxiliares pueden heredar el extra_body del proveedor, con precedencia de ajustes propios.
- auxiliary.compression.reasoning_effort: none; auxiliary.compression.extra_body.enable_thinking: false. Conservados.
- Basalt separa nivel de plantilla y límite de tokens; frontend.py traduce reasoning_budget (alias llama.cpp) a low hasta 2048, medium hasta 8192, high por encima. No confundir con reasoning_budget_tokens, que limita la generación sin esa traducción automática. Apagado explícito de thinking tiene precedencia en frontend.
- Defaults de servicio: thinking_loop_tokens 256 (repetición consecutiva de token), thinking_max_codeblocks 0, force_call_on_reopen false, answer_room auto, reasoning_budget_tokens global 0. Detector stagnated cuenta bloques de código cerrados, no bucles semánticos. Sin cambios globales.
## E — API directa
Mismo modelo, effort low, temperature 0, max_tokens 24576, dos preguntas (2 vdev RAIDZ2 de 6x4TB; recuperación de tabla Oracle19c sin retroceder producción). Una ejecución por celda, caché reutilizada en sucesivas peticiones. Todos finish stop.
| Tarea | Presupuesto | Thinking | Completion | Segundos |
|---|---:|---:|---:|---:|
| ZFS | 16384 | 322 | 668 | 6.011 |
| ZFS | 8192 | 298 | 652 | 5.708 |
| ZFS | 4096 | 196 | 565 | 4.990 |
| ZFS | 2048 | 203 | 557 | 4.525 |
| RMAN | 16384 | 5224 | 9385 | 85.246 |
| RMAN | 8192 | 5652 | 8747 | 79.204 |
| RMAN | 4096 | 3163 | 7258 | 65.787 |
| RMAN | 2048 | 2064 | 5608 | 47.392 |
El último caso es compatible con agotamiento de presupuesto y cierre de thinking; 16 tokens adicionales contabilizados. No inferir equivalencia estadística o calidad. Todos presentan errores técnicos: tolerancia RAIDZ2 contradictoria; RMAN 16K inventa NOTRUNCATE, 8K omite RECOVER TABLE e inventa TABLE_EXISTS_ACTION=FAIL, 4K propone opciones inexistentes de importación; 2K no se declara validado integralmente. Respuestas sin evidencia no son recetas operativas. Log local /opt/basalt-ada-080-lab/reason01-budget-validation.txt.
## F — Hermes real
Mismo prompt sobre RMAN RECOVER TABLE con QMD y DonSeTch, citas/páginas, sin operaciones de BBDD. Sesiones nuevas. Una ejecución por configuración.
| Métrica | 16384 | 4096 |
|---|---:|---:|
| Tiempo s | 78 | 80 |
| Skills | 3 | 1 |
| Comandos | 1 | 0 |
| Scripts | 3 | 2 |
| Herramientas (contador CLI) | 7 | 11 |
| Contexto aproximado | 41.2K | 37.5K |
| Indicador generación tok/s | 125 | 120 |
Ambas respuestas localizan RECOVER TABLE, NOTABLEIMPORT, REMAP_TABLE y fuentes oficiales. 4K añade alternativa clásica y página física917, omite ARCHIVELOG explícito en requisitos y tiene problemas de orden de cláusula PDB en esquema genérico. No auditoría independiente exhaustiva de citas. Ambas reiteran planificación y redescubren QMD, 16K carga skill de ingestión y ledger, 4K prueba URLs 404. No mejora de tiempo demostrada. 
G: journal filtrado vacío; engine.log secuencia slot5 09:53:03–09:54:22 temporalmente compatible con F2, diez generaciones de 625/667/260/1012/807/1167/439/250/269/2896 tokens (8392 acumulados), máximo2896, 117.8–146.8 tok/s, hit95.4–97.5%. Sin error visible. Ninguna generación alcanza4096 tokens totales; no hay prueba de presupuesto recibido ni desglose thinking en esos logs. No atribuir todas las entradas a una sesión sin ID correlacionado.
## Restauración confirmada por operador
Backup /root/.hermes/config.yaml.bak-reason01-20261217-095215 (chmod600). Se probó 4096 mediante CLI y se restauró:
```bash
hermes config set providers.basalt-b15d.extra_body.reasoning_budget_tokens 16384
hermes config get providers.basalt-b15d.extra_body
hermes config get auxiliary.compression.reasoning_effort
hermes config get auxiliary.compression.extra_body
```
Salida final 16384 / none / enable_thinking false. No cambio Basalt ni Open WebUI. Sesiones nuevas necesarias para verificar configuración efectiva; procesos ya abiertos podrían conservar valores previos. No reinicios realizados por esta campaña.
## Decisión y siguiente paso
Conservar 16K, no más tuning sintético ni controles globales. Priorizar conocimiento persistente y conciso de herramientas mediante mecanismos nativos Hermes: QMD = skynet-knowledge MCP search_knowledge; Hound = DonSeTch; MinerU = ingestión, no consulta; Proxmox y phpIPAM con permisos existentes. Inspeccionar memoria/instrucciones y skills antes de modificar; no almacenar secretos, no duplicar manuales, no ampliar permisos. Medir una tarea real después. Validación automática de compresión con NVFP4 sigue pendiente.
