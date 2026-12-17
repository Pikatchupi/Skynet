# CTX-COMP03-B — aceptación funcional de compresión Hermes
Fecha: 2026-12-17 UTC. Estado: VALIDADO FUNCIONALMENTE en una sesión real con dos compresiones automáticas consecutivas; no equivale a validación universal ni reconstrucción limpia. Evidencia: salidas del operador de agent.log y journalctl skynet-inference; informe de trabajo HERMES-INSTALL01, commits 31fac3e y 6c7cdcd.

## Configuración aceptada
Hermes CT251 v1.0.5 e84079c39520; Basalt CT250 qwen4-base, contexto 131072, sin cambio de modelo/drafter. Mantener compression.threshold_tokens=81920, proactive_prune_tokens=65536, target_ratio=0.20, protect_last_n=8, max_attempts=5 (resto según checkpoint histórico, contrastar en vivo). Auxiliar exclusivamente: provider main, model qwen4-base, reasoning_effort none, extra_body.enable_thinking false, timeout 120. Valores persistidos verificados por hermes config get. API directa Basalt con thinking false: cero tokens de razonamiento según prueba previa del operador; no extrapolar contador a llamadas Hermes.
Receta incremental sobre checkpoint CTX128:
```sh
hermes config set auxiliary.compression.provider main
hermes config set auxiliary.compression.model qwen4-base
hermes config set auxiliary.compression.reasoning_effort none
hermes config set auxiliary.compression.extra_body.enable_thinking false
```
Verificar tipo booleano false y configuración efectiva con hermes config get auxiliary.compression. Comandos de receta reconstruidos; no se ha repetido instalación limpia. Backup protegido de config.yaml antes de cambios; nueva sesión CLI para comprobar valores, reinicio de servicios solo en ventana autorizada si necesario. No cambiar thinking del modelo principal.

## Evidencia
Baseline 07:22:11 UTC, agent.log 19337 líneas, tres servicios activos. Manual 01:17:08–01:17:26: 48253→24068, Basalt s7 pp=4855 tg=2000 end=stop, ~18 s por correlación temporal (no duración integral Hermes).
Automáticas en sesión local-894991bc... (HERMES-INSTALL01):
| UTC inicio | total ms | aux ms | aux prompt estimado | Basalt pp | Basalt tg | contexto estimado antes/después | prompt real posterior |
|---|---:|---:|---:|---:|---:|---|---:|
| 07:26:02 | 17717 | 17612 | 6260 | 6337 | 1881 | 83507 / 36451 | 40392 |
| 07:29:32 | 66714 | 66512 | 26157 | 32493 | 7506 | 83873 / 38627 | 47919 |
Ambas post_tool, committed, in_place_committed, sin fallback, cola 0 ms, 1/5 intentos y rearme confirmado por proveedor. Poda 10/32 resultados de herramientas. Basalt s5/s8 end=stop, 117.2/127.4 t/s. No thinking budget observado en ambas ventanas; contador explícito reasoning_tokens no disponible, tg no equivale necesariamente a tokens de resumen. Segunda compresión: warning reply_anchor (última respuesta no reinsertada para alternancia estricta); conservación semántica no exhaustivamente probada. Auditoría finalizada 9m24s, contexto final ~67.2K, dos compresiones, sin reset observado. Entregables parciales publicados; auditoría interna de otros CT pendiente.
Histórico aux ms: 184083,81490,126361,141527,46568,146812,79533,69382. Comparación orientativa, cargas no idénticas. Histórico snapshot_stale, lock_contended y agotamiento a ~130K; no observados en estas dos compresiones. La segunda actual dedica ~59 s a generación; no afirmar que todos los problemas estén resueltos.

## Candidatos NO aplicados al cierre
CTX-COMP04: threshold_tokens=106496 (104 Ki tokens), mantener resto idéntico. Margen baja de 49152 a 24576; probar nueva sesión y trabajo real, vigilar poda, commit, rearme, overflow, resets y preservación de instrucciones. Revertir a 81920 ante regresión. CTX-COMP05: investigar límite nativo de longitud de resumen sin degradar calidad; CTX-BUDGET01: investigar presupuesto de ejecución observado, distinto de contexto. No introducir parches.
