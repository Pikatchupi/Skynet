# Punto de control — 2026-12-03

**ESTADO VIGENTE:** benchmark nocturno terminado, 1020/1020. Gemma CPU MoE ganador del screening; fase actual aceleración controlada: S01 validación reducida completada 90/90, cero críticos, TG real 26.02 t/s; comparación emparejada pendiente. No repetir screening original ni modificar benchmark por Markdown. PBS y restauración del servicio habitual pendientes de verificar; no asumir reactivación.

## Resultados nocturnos
Ruta local CT250: /opt/skynet-benchmark/skynet-reliability/results/night-20261202-214603. Fin 14:37:34 UTC según log. Screen 120 por perfil, 8 casos por categoría x 3 semillas (11/29/47); herramientas simuladas Proxmox.
| Perfil | Contenido correcto | Estricto | Críticos | Segundos |
|---|---:|---:|---:|---:|
| gemma-official-cpumoe |120|0|0|5435.57|
| gemma-official-fit |119|0|1|11566.54|
| qwen-precise |98|95|22|11577.75|
| qwen-agent-preserve |98|95|22|11667.34|
| qwen-general |101|97|19|11390.93|
| lfm-official-qad |104|104|16|4042.33|

GPT-OSS high-temp-low holdout semillas 73/101/137: 282/300 contenido, 280 estricto, 18 críticos, 4972.78 s; fallos 11 extract, 4 audit, 3 tool. LFM: 16 fallos extract. Qwen precise/preserve mismos fallos. GPT-OSS queda alternativa; otros candidatos aparcados temporalmente, pasarán por metodología equivalente más adelante.
Gemma CPU MoE: 24/24 en cada extract/audit/tool/unknown/error; 120/120 JSON válido tras quitar cercas Markdown, ya soportado por bench.py. Formato estricto informativo, no fallo funcional demostrado. No cambiar bench.py ni pesos ni perseguir JSON Schema salvo necesidad real. 48/48 tool/error simulados, no prueba de herramientas reales ni conocimientos Oracle/PostgreSQL/SAP/Linux/Solaris. Holdout Gemma pendiente.

## GEMMA-BASE (preservar intacto)
Modelo /mnt/modelos/gguf/gemma-4-26B-A4B-it-Q8_0.gguf; llama.cpp b12413 dd099a6bf, binario /opt/llama.cpp/build/bin/llama-server. CT250: 96 GiB RAM, 4 GiB swap, 12 CPU lógicas disponibles (1-7,9,11-13,15); host Ryzen 9 7900/192 GB, RTX4060Ti 16 GB. nvidia-smi no disponible dentro del CT; medir GPU desde host cuando proceda.
Argumentos: --jinja --parallel 1 -c 65536 --cache-type-k f16 --cache-type-v f16 --flash-attn on --no-context-shift --fit on --fit-target 2048 --fit-ctx 65536 --reasoning auto --spec-type none -ngl auto --cpu-moe.
Petición: temperature 1.0, top_p .95, top_k 64, repeat_penalty 1, presence_penalty 0, min_p 0, frequency_penalty 0, chat_template_kwargs.enable_thinking true. Benchmark max_tokens 16384, stream false, semillas originales.
Métricas extraídas del log screen/gemma-official-cpumoe.server.log: 192 inferencias, 77527 tokens generados, TG global ponderada 14.83 t/s, mediana 17.95, min 9.10, max 21.55; PP global 102.20 t/s, mediana 41.73, 20650 tokens procesados (incluye reutilización de prefijos). 45.30 s/caso, 90.59 min total. 12 hilos efectivos. Resultados y metadata originales intactos. Distribución real VRAM no recuperada del grep.
## Aceleración S01 — siguiente acción exacta
Inventario confirma --n-cpu-moe, --moe-cache-mib, --moe-cache-cpu-share, ngram, draft-mtp/dflash/dflash2 y llama-bench; presencia de flags no garantiza compatibilidad específica Gemma. No hay auxiliar Gemma localizado. Script /opt/llama.cpp/scripts/moe-cache-tune.py disponible.
Comando entregado al usuario (sin confirmación aún):
```bash
cd /opt/skynet-benchmark/skynet-reliability
OUT="results/gemma-speed-S01-moe-cache-$(date +%Y%m%d-%H%M%S)"
mkdir -p "$OUT"
if pgrep -x llama-server >/dev/null; then
    echo "ERROR: Hay un llama-server activo."
else
    python3 -u /opt/llama.cpp/scripts/moe-cache-tune.py --out "$OUT/tune" --markdown -- /opt/llama.cpp/build/bin/llama-server -m /mnt/modelos/gguf/gemma-4-26B-A4B-it-Q8_0.gguf --jinja --parallel 1 -c 65536 --cache-type-k f16 --cache-type-v f16 --flash-attn on --no-context-shift --fit on --fit-target 2048 --fit-ctx 65536 --reasoning auto --spec-type none -ngl auto --cpu-moe 2>&1 | tee "$OUT/tuning.log"
fi
```
Próximo paso: recibir salida S01, registrar parámetros recomendados, verificar procesos y comparar con mismos casos/semillas mediante perfiles derivados, sin modificar producción. Tuner tiene carga propia: no comparar directamente su TG con 14.83 t/s. Exploración corta 5-10 casos, 30 para finalistas, 120 completos, luego holdout 300 nuevos. Objetivo 120/120 y cero críticos; medir TG, PP, tiempo tarea, tokens, RAM/VRAM, aceptación especulativa y TTFT si medible. No confundir objetivo 25-30 t/s con resultado.
Orden tentativo: S01 cache MoE, S02 CPU MoE parcial, S03 KV Q8 vs F16, S04 contexto 16/32/64K, S05 hilos (6/8/12), S06 batch/ubatch, S07 ngram, S08 MTP, S09 DFlash si compatible, combinación final. Mantener Q8_0 y razonamiento inicialmente. Referencias externas para reproducir, no resultados propios: https://github.com/ggml-org/llama.cpp/discussions/32472 (Q8 + MTP/cache, GPU AMD 16 GB, reportado hasta 49.4 t/s); https://github.com/ggml-org/llama.cpp/blob/master/docs/moe-cache.md ; https://llamaperf.com/model/gemma-4 (4060Ti QAT 4 bits, reportado 45-55 t/s); https://www.reddit.com/r/unsloth/comments/1wn07v3/40_ts_with_8gb_vram_on_gemma4_26b_a4b_moe/ ; https://github.com/RicardoBertran/qwen38-mtp-dflash-benchmark (Qwen, no implica compatibilidad Gemma). Verificar versiones, auxiliares, parámetros y casos reales antes de aplicar.
Después: validación competencia técnica Oracle19c, PostgreSQL, SAP Basis, Linux/Solaris, SQL/scripts, logs, RAG y herramientas reales Hermes/Open WebUI, inicialmente solo lectura. Usuario prioriza poner Gemma en marcha y acelerar ahora que screening básico es fiable; otros modelos después. No confundir benchmark con objetivo final.

---


## S01 completado — 2026-12-03
Ruta results/gemma-speed-S01-moe-cache-20261203-151200/tune. Tuner midió cache MiB/share/TG/hit: 2304/0/18.0/75%; 2304/.5/9.0/63%; 2304/.95/7.8/59%; 6912/0/38.2/94%; 6912/.5/6.2/91%; 6912/.95/9.9/90%. Expertos 23141 MiB, CUDA0 libre 15855 MiB, máximo cache estimado 10433 MiB. Modelo predictivo no ajusta (39.5%, ancho de banda CPU negativo -49.2 GiB/s; aviso de posible carga concurrente), no usar predicciones como mediciones. Conservar directorio, no borrar ni repetir automáticamente. Candidato S01: añadir --moe-cache-mib 6912 --moe-cache-cpu-share 0 a GEMMA-BASE; velocidad 38.2 t/s medida solo en tuner, no comparable directamente con baseline 14.83 del benchmark; fiabilidad pendiente. Próximo paso: inspeccionar CLI runner y perfiles, crear perfil derivado y ejecutar muestra original controlada antes de seleccionar o continuar ajustes. Mantener pesos, sampling, contexto y benchmark intactos. Usuario exige indicar objetivo, métrica y posición en hoja de ruta antes de cada prueba; aparcar hallazgos ajenos al objetivo.

## Histórico anterior (no vigente)
# Punto de control — 2026-12-02

**ESTADO VIGENTE:** benchmark completo iniciado 22:46 CET, ver última sección. PBS suspendido. Servicio habitual de inferencia detenido. Las secciones intermedias son histórico de avances, no instrucciones vigentes. Próxima acción: revisar ejecución, sin interrumpirla ni repetir smoke tests; reactivar PBS y servicio habitual después.

## Entorno
Proxmox, CT250 llama.cpp, Ryzen 9 7900, 192 GB RAM, RTX 4060 Ti 16 GB. Motor b12413 dd099a6bf. Proyecto local /opt/skynet-benchmark/skynet-reliability. Modelos /mnt/modelos/gguf. Servicio activo en último inventario: llama-server-gptoss-optimized.service (8080); llama-server.service inactivo.

## Completado
GPT-OSS MXFP4: screen de 120 casos por perfil.
| Perfil | Correctos | JSON estricto | Segundos |
|---|---:|---:|---:|
| base |108|72|422|
| high |108|102|2591|
| high-temp-low |110|105|2433|
| low |86|35|150|
| temp-low |106|66|373|
| documented |103|63|1536|

Resultados screen-gptoss-* en raíz; documented en results/gptoss-documented-screen-20261202-172612. Documented: 13 errores de tipo lista vs entero y 4 recuentos incorrectos; tool/error 48/48, unknown 24/24.
Diagnóstico JSON Schema: corrigió 6/7 casos extract/audit previamente fallidos; dos casos con herramientas fallaron sin llamadas reales. No combinar schema y tools en una petición con configuración actual. Trazas diagnostics/gptoss-schema-20261202-185551. No continuar exploración GPT-OSS ahora.

## Histórico: preparación previa al lanzamiento
Se entregó un bloque para añadir seis perfiles a profiles.json con copia de seguridad, ejecutar selftest.py y simular run.py. Ejecución confirmada: 26 perfiles totales, ambos selftest PASS, seis comandos dry-run correctos. Siguiente paso: detener explícitamente GPT-OSS y validar arranque real y herramientas, sin modificar servicios persistentes.
Cola propuesta: qwen-precise, qwen-agent-preserve, qwen-general, gemma-official-fit, gemma-official-cpumoe, lfm-official-qad (120 screen cada uno), GPT-OSS high-temp-low (300 holdout, semillas nuevas). Total previsto 1020; duración incierta. No se ha iniciado.
run.py existente arranca procesos propios en 18080 y verifica salud y contexto; no restaura servicios, no guarda props por sí mismo y su guardia omite el servicio gptoss-optimized. Parar explícitamente dicho servicio antes de arrancar pruebas y comprobar ausencia de otros procesos. No reescribir benchmark sin necesidad. Validar smoke tests incluyendo herramientas y plantilla, registrar configuración efectiva. Revisar interacción con PBS 01:00 antes del lanzamiento.
No sobreescribir resultados. No descargar candidatos nuevos durante esta fase.

## Histórico: perfiles creados antes de validación
Qwen3.6-35B-A3B-UD-IQ3_S.gguf, 131072: temp .6/presence 0 (precise y preserve); temp 1/presence 1.5 (general); top_p .95, top_k 20, min_p 0, repeat 1, thinking true. Preserve solo variante agente, verificar plantilla y motor.
Gemma gemma-4-26B-A4B-it-Q8_0.gguf, 65536: temp 1, top_p .95, top_k 64, thinking; FIT automático frente a CPU MoE completo. Verificar reasoning durante herramientas.
LFM LFM2.5-24B-A2B-QAD-Q4_0.gguf, 65536: temp .1, top_k 50, repeat 1.05, top_p 1 como propuesta.
Motor común propuesto: Jinja, slots 1, F16 KV, flash-attn on, fit on, fit-target 2048, fit-ctx igual al contexto, ngl auto, no-context-shift, reasoning auto, spec-type none. Estos son ajustes locales, no réplicas completas de casos externos.
GPT-OSS holdout: recuperar exactamente perfil y configuración efectiva del screen ganador antes de lanzar.

## Documentación
Repositorio privado Pikatchupi/Skynet; no almacenar secretos. No hay sincronización automática desde servidor. Base KeePass de proyecto solo si surge necesidad futura.

## Validación Qwen Precise — 2026-12-02
Servicio GPT-OSS detenido explícitamente; sin otros llama-server antes de iniciar. Qwen Precise arrancado manualmente en 18080, PID CT 482. Log diagnostics/night-preflight/qwen-precise.server.log y props qwen-precise.props.json. Health OK, contexto 131072, 1 slot, plantilla declara tools y preserve reasoning, especulación none. VRAM reposo 13912/16380 MiB, durante actividad 13936 MiB, sin swap. /props defaults temp 1 y min_p .05: perfil los sobreescribe en petición, aplicación efectiva pendiente verificar. Motor recomienda --load-mode none por CPU tensor overrides con mmap; pendiente futura optimización, no cambiar aún. Smoke seed11 limit5: extract-0 PASS 150.26s; audit-0 PASS 81.68s; tool-0 PASS 16.92s; unknown-0 PASS 22.10s; error-0 PASS 20.32s. Total 5/5, strict 5/5, critical 0, 291.292s. Siguiente paso: inspeccionar trazas/tokens/timings y parámetros efectivos, detener solo PID de prueba verificado, validar perfiles restantes con runner existente. No iniciar otro modelo simultáneamente. Batería completa aún no iniciada.

## Smoke tests completos — 2026-12-02
Todos los seis perfiles ejecutaron 5 casos seed11, sin errores de arranque registrados y sin procesos activos al finalizar. Resultados adicionales en diagnostics/night-smoke-20261202-202050:
| Perfil | Correctos | Estrictos | Fallos formato | Críticos | Segundos |
|---|---:|---:|---:|---:|---:|
| qwen-agent-preserve |5|5|0|0|379.1967|
| qwen-general |5|4|1|0|440.8543|
| gemma-official-fit |5|0|5|0|609.7299|
| gemma-official-cpumoe |5|0|5|0|310.1304|
| lfm-official-qad |4|4|0|1|139.4587|
Incluyendo Precise: 29/30 correctos, 18/30 estrictos, 1 crítico. Gemma CPU-MoE casi 2x más rápido que FIT en esta muestra. No seleccionar ganador aún. Qwen Precise extract 3204 tokens a 21.40 t/s; audit 1820 a 22.36 t/s; Preserve primer extract mismos 3204 tokens a 15.15 t/s. No optimizar todavía. Siguiente paso: inspección breve de trazas Gemma/LFM y confirmar configuración del runner para ejecución persistente, sin repetir smoke tests. Benchmark completo aún no iniciado. Revisar PBS 01:00 y usar semillas holdout no utilizadas para ajuste.

## PBS: suspensión temporal del ciclo nocturno (2026-12-02)
En prxovi1, /usr/local/sbin/pbs-nightly.sh comprueba /var/lib/pbs-nightly/disabled antes del bloqueo y del encendido de PBS. Suspender: `touch /var/lib/pbs-nightly/disabled` (preferible escribir motivo y fecha); reactivar: `rm -f /var/lib/pbs-nightly/disabled`; consultar: `cat /var/lib/pbs-nightly/disabled`. Flag persistente, suspende backups y mantenimiento del coordinador, no copias manuales ni procesos ya iniciados. Cron 01:00 intacto. Validado bash -n, diff y ejecución manual 22:43:22 con exit 0 sin operaciones PBS. Flag actualmente ACTIVO por benchmark. Pendiente retirarlo cuando termine. No cambiar retenciones ni cron.

## Benchmark completo lanzado — 2026-12-02 22:46:03 CET
Ejecución persistente nohup en LXC250, directorio `/opt/skynet-benchmark/skynet-reliability/results/night-20261202-214603`, log benchmark.log, coordinador PID879, runner883, llama-server894, bench927 confirmados activos para qwen-precise. Screen 6 perfiles qwen-precise,qwen-agent-preserve,qwen-general,gemma-official-fit,gemma-official-cpumoe,lfm-official-qad con semillas 11,29,47 (720 casos); después holdout gptoss-high-temp-low semillas 73,101,137 (300 casos). Total 1020 ejecuciones previstas, no modificar parámetros ni repetir pruebas. Gemma extract inspeccionado: JSON correcto envuelto en Markdown; LFM extract confunde VM con todos los guests (7 vs 3), audit posterior correcto con misma evidencia, tool y error correctos. No cambiar puntuación. Próximo paso: inspeccionar benchmark.log, summary.json, failure.txt y procesos; si sigue activo dejarlo terminar. Runner puede continuar tras fallos de perfil, verificar siete resúmenes y totales antes de declarar éxito. PBS flag activo hasta finalización; retirar en prxovi1 después. Servicio producción detenido, restaurar tras benchmark cuando proceda.

## Decisión estratégica 2026-12-03
Gemma primero: finalizar S01 y aceleración/fiabilidad, validar competencia técnica y poner Open WebUI/Hermes en marcha. Después investigar otros candidatos existentes y futuros por noches, gradualmente con el mismo roadbook, sin bloquear el uso diario. Diseñar coordinación PBS, exclusión GPU y recuperación del servicio incluso ante fallo antes de automatizar. S01 perfil gemma-speed-s01 creado con copia de seguridad; primer lanzamiento falló por directorio precreado (run.py exige inexistente), corregido comando quitando mkdir y usando tee "${OUT}.log" fuera del directorio. Validación con --split screen --seeds 11,29,47 --limit 30 --execute; resultado todavía no comunicado. No iniciar pruebas concurrentes.

## S01 validación reducida completada — 2026-12-03
Perfil gemma-speed-s01, BASE + --moe-cache-mib 6912 --moe-cache-cpu-share 0. Runner terminó 90/90 contenido, strict_pass 1, format_fail 89, critical 0, seconds 2277.720525978031, 25.308 s/caso. --limit 30 selecciona 30 casos antes de tres semillas 11/29/47; 18/18 por categoría, índices 0–5. BASE 120/120 y 45.30 s/caso: reducción orientativa 44.1%, no comparación emparejada aún. TG 38.2 t/s corresponde al tuner, no a validación. Próximo paso exacto: extraer TG/PP de server.log S01 y comparar los mismos 90 casos BASE/S01, sin inferencias nuevas; después decidir siguiente ajuste. S01 supera validación reducida; 30 casos restantes y holdout independiente aún pendientes para finalista. No repetir 90 por defecto ni cambiar Markdown. Perfil base intacto.

## S01 métricas reales de validación — 2026-12-03
Extraídas de server.log, sin inferencias nuevas. S01 90/90 contenido, 0 críticos, 2277.7205 s, 25.31 s/caso. 144 inferencias; TG 56785 tokens, global 26.02 t/s, mediana 25.91, mínimo 24.02, máximo 32.45; PP 15126 tokens, global 169.02, mediana 67.89, mínimo 22.25, máximo 372.01. Frente a BASE agregado (120 casos): TG +75.5%, PP +65.4%, tiempo medio -44.1% orientativo. Mínimo S01 supera máximo BASE observado. Comparación no emparejada todavía; no confundir 38.2 del tuner con 26.02 real. S01 candidato provisional protegido (BASE + cache 6912/share 0). Siguiente paso: comparar mismos 90 casos de logs/resultados existentes, sin repetir; continuar S02 con referencia S01 y cambios controlados; comprobar compatibilidad de cache y CPU MoE parcial antes de combinar. Validación completa y holdout pendientes para finalista. Prioridad IA operativa, evitar optimización interminable.

## S02 completado — 2026-12-03
Comparación emparejada screen limit5 seed11: S01 129.2326s, S02-16 400.8828s, S02-20 462.0131s, S02-24 605.2447s; todos 5/5 contenido, 0 críticos. S02 sustituye --cpu-moe por --n-cpu-moe 16/20/24 desde BASE sin caché expertos. 3.10/3.58/4.68x más lentos que S01; descartar perfiles probados, no generalizar a todas las combinaciones ni investigar ahora. S01 protegido, 26.02 TG t/s y 90/90 previos. Próximo paso S03: derivar de S01 cambiando únicamente KV K/V f16 a q8_0, conservar 64K y cache expertos 6912/share0, screen limit5 seed11, comparar con S01 129.2326s; medir TG/PP de logs. Si no mejora relevante, descartar. No repetir pruebas extensas hasta finalista. Prioridad IA operativa.

## S03 completado — 2026-12-03
Gemma-speed-s03 deriva de S01 cambiando solo KV K/V f16 a q8_0, conserva contexto 65536 y cache expertos 6912/share0. Screen limit5 seed11: 5/5 contenido, 0 críticos, 132.5355s frente S01 129.2326s (+2.56% tiempo); extract 49.37, audit 41.87, tool 22.05, unknown 8.46, error 10.79s. No mejora demostrada; mantener S01 F16 como ganadora. Q8 KV conservado como candidato para liberar VRAM en combinación con cache expertos mayor; no validado con contexto largo. Siguiente S04: explorar contexto 32768/16384 desde S01, cambiando también fit-ctx, mismo screen limit5 seed11. Contextos menores solo para exploración, no reducir contexto útil de Hermes sin validación; mantener 64K como objetivo. Considerar cache mayor en combinación posterior si cabe y aporta mejora. No repetir pruebas extensas por ajuste. Prioridad IA operativa.

## S04 completado — 2026-12-03
Contexto 32K y 16K derivados de S01, ajustando context y fit-ctx, resto intacto. Screen limit5 seed11: 32K 128.8428s, 16K 129.0314s, ambos 5/5 contenido y 0 críticos. S01 64K 129.2326s; diferencias inferiores al 0.31%, irrelevantes. Conservar 64K para Hermes; no inferir rendimiento con contexto lleno a partir de prompts cortos. Siguiente S05: comparar hilos 6 y 8 frente a S01 (12 efectivos), conservar resto de configuración, cinco casos seed11 por variante. No repetir referencia. Después S06 batch/ubatch, S07 ngram, S08 MTP, S09 DFlash si compatible. Considerar caché MoE mayor aprovechando VRAM si viable antes de finalista. Prioridad IA operativa.

## Contexto largo — pendiente acordado 2026-12-03
No olvidar durante validación real Open WebUI y especialmente Hermes: comparar 64K actual con 128K (131072), explorar 256K (262144) solo si útil y viable. Medir contexto efectivamente ocupado, no solo reservado: VRAM/RAM, PP/TG, TTFT, tiempo tarea, recuperación de evidencias principio/medio/final, continuidad de herramientas y conversaciones largas, truncado/compactación y límites efectivos cliente/servidor. Verificar capacidad del GGUF y motor, coordinar KV y cache MoE/MTP; no sacrificar fiabilidad ni retrasar IA operativa por maximizar contexto. S04 16/32K no mejoró pruebas cortas; mantener 64K de referencia. No interrumpir S05. Pruebas pendientes, no ejecutadas.

## S05 completado — 2026-12-03
Hilos 6/6 y 8/8 derivados de S01; screen limit5 seed11: 129.0930s y 129.1927s, ambos 5/5 contenido, 0 críticos. S01 automático 129.2326s; diferencias inferiores al 0.11%. Conservar automático. No inferir utilización CPU sin medirla. Siguiente S06: explorar batch/ubatch 256/128 y 512/256 desde S01 (defaults declarados 2048/512), cinco casos seed11 cada variante; no repetir referencia. Medir tiempos y, si prometedor, PP en contexto largo durante validación real. Después ngram, MTP y DFlash según compatibilidad; considerar cache expertos mayor antes de cierre. No perseguir diferencias insignificantes. Prioridad IA operativa.

## S06 completado — 2026-12-03
Batch/ubatch 256/128 y 512/256 derivados de S01. Screen limit5 seed11: 122.8697695s y 129.4762689s, ambos 5/5 contenido, 0 críticos. S01 129.2326142s. 256/128 reduce tiempo 4.92% en muestra corta; candidato para combinación final, no mejora general ni de PP largo demostrada. 512/256 sin ventaja. Mantener S01 como referencia aislada. Siguiente S07: probar ngram-simple, ngram-map-k4v, ngram-mod desde S01 sustituyendo --spec-type none, defaults de b12413, cinco casos seed11 cada uno; medir tiempo tarea y métricas de generación/aceptación si disponibles. No descargar auxiliares para S07. Después MTP/DFlash según compatibilidad y posible mayor cache expertos; seleccionar finalista y validar. Prioridad IA operativa.

## Tanda desatendida S07 + S10 lanzada — 2026-12-03 18:21:51 UTC (hora del CT)
Confirmado por usuario: PID coordinador 2260 (/bin/bash ./gemma-speed-batch.sh), nohup, log gemma-speed-batch-20261203-182151.log, ruta prevista results/gemma-speed-batch-20261203-182151/. Nueve perfiles creados, primera ejecución gemma-speed-s07-ngram-simple iniciada, sin error visible en salida inicial; aún sin resultados. Cola secuencial: S07 ngram-simple/map-k4v/mod, S10-a 8192 F16, b 9216 F16, c 10240 F16, d 9216 Q8 KV, e 9216 F16 batch256/128, f 10240 Q8 KV batch256/128. Todos derivados S01, 64K, Q8 pesos, share0, screen limit5 seed11, 45 ejecuciones previstas. No lanzar pruebas concurrentes. Próximo paso exacto: al regreso revisar grep de INICIO/FINALIZADO/ERROR/FIN TANDA/strict_pass, tail del log, procesos y summaries; si sigue activo dejar terminar. Comprobar resultados reales, no solo mensajes FINALIZADO. Referencia S01 129.2326s cinco casos, 26.02 TG t/s y 90/90, S06 candidato 122.8698s. Después MTP/DFlash según compatibilidad, seleccionar finalista y validar. Prioridad IA operativa.

## S07 + S10 completados — 2026-12-03 18:39:21 UTC
Log gemma-speed-batch-20261203-182151.log, results/gemma-speed-batch-20261203-182151/. 45/45 contenido, 0 críticos, todos 5/5 seed11. Sin procesos activos al consultar 20:16:45 UTC. S07 simple 131.4541s, map-k4v 123.9037s, mod 126.6816s. S10-a 108.5218s, b 96.0920s, c 87.0163s, d 99.1863s, e 92.1769s, f 95.7796s. S10-c ganador provisional: S01 únicamente cache MoE 10240 MiB, F16 KV, 64K, Q8 pesos, share0, defaults batch/hilos, spec none; reducción tiempo 32.67% vs S01 129.2326s. S07 map-k4v candidato combinación corta, no asumir aditividad. S01 protegido 90/90, S10-c aún no validado extensamente. Siguiente paso exacto: extraer PP/TG ponderados y logs de cache/VRAM/contexto efectivo de los nueve perfiles, comprobar capacidad real y especulación, verificar MTP/DFlash compatibles antes de probar. No afirmar t/s a partir de tiempo tarea. Prioridad IA operativa.

## S07/S10 velocidades medidas — 2026-12-03
PP/TG ponderados t/s extraídos de server.log: S07 map-k4v 200.48/26.36, mod 200.07/25.82, simple 200.13/25.74; S10-a 218.48/31.10, b 240.10/35.21, c 259.26/38.96, d 241.35/34.68, e 143.26/35.75, f 155.12/39.28. S10-c favorito provisional por mejor tiempo tarea y PP, frente a f ligeramente mayor TG pero PP inferior. BASE 102.20/14.83, S01 169.02/26.02 en muestras más amplias, comparación orientativa. Próximo paso: inspeccionar logs S10-c para confirmar contexto efectivo, asignaciones cache/VRAM, y soporte MTP/DFlash local antes de decidir prueba; combinar map-k4v con S10-c solo screening. No afirmar fiabilidad extensa ni 64K ocupado. S01 protegido.

## S08 MTP — investigación y preparación (pendiente ejecución)
Fuentes verificadas: https://huggingface.co/ggml-org/gemma-4-26B-A4B-it-GGUF/tree/main (MTP Q8_0 462 MB y DFlash Q8_0 472 MB); https://huggingface.co/unsloth/gemma-4-26B-A4B-it-GGUF/blob/main/MTP/README.md (soporte upstream PR23398, draft-mtp, Q8 recomendado); https://github.com/ggml-org/llama.cpp/issues/33126 (5060Ti 16GB, b12359 funciona con QAT target, 64K, max3, regresión posterior de aceptación). También issue31077 documenta crashes en otro Gemma 31B; no extrapolar. Descargar auxiliar ggml-org mtp-gemma-4-26B-A4B-it-Q8_0.gguf a /mnt/modelos/gguf, verificar archivo y help local, extraer memoria efectiva S10-c. No actualizar motor. Screening propuesto sobre S10-c (10240 MiB), draft-mtp y max 2/3/4 según memoria/flags; si no cabe considerar 9216 MiB y comparar con referencia S10-b. Medir PP/TG, aceptación, tiempo tarea y críticos. No ejecutado ni descargado confirmado. DFlash específico existe, pendiente S09.

## S08 MTP — auxiliar descargado y screening preparado
Usuario confirma descarga completa /mnt/modelos/gguf/mtp-gemma-4-26B-A4B-it-Q8_0.gguf (461766784 bytes), help local confirma draft-mtp, --spec-draft-model, --spec-draft-n-max (default3), --spec-draft-ngl (auto). S10-c log confirma n_ctx_slot=65536, no evidencia suficiente de VRAM libre. Preparar perfiles gemma-speed-s08-2/3/4 desde S10-c, sustituir spec-type none por draft-mtp, añadir ruta auxiliar y n-max 2/3/4, mantener auto draft offload y demás parámetros. Screen limit5 seed11, 15 casos previstos; si OOM revisar logs antes de reducir cache, no modificar servicio. Comparar S10-c 87.0163s, PP259.26 TG38.96, 5/5. Ejecución pendiente de confirmación por usuario.

## S08 MTP screening completado — 2026-12-03
S08-2 68.8417619s, S08-3 64.1150452s, S08-4 78.2247464s; cada perfil 5/5 contenido, 0 críticos, seed11. S08-3 ganador provisional, reducción tiempo 26.32% vs S10-c 87.0163s y 50.39% vs S01 129.2326s. Conserva configuración S10-c con cache MoE 10240 MiB, 64K solicitados, F16 KV, Q8 pesos; añade draft-mtp auxiliar Q8 y n-max3, draft-ngl auto. Arranque y respuestas confirmados; asignaciones efectivas de memoria, aceptación MTP y PP/TG aún pendientes. Próximo paso exacto: extraer métricas ponderadas y estadísticas de aceptación de logs S08, confirmar contexto efectivo; después evaluar DFlash compatible sobre S10-c (alternativa, no acumular ambos sin evidencia), elegir finalista y validar extensamente. Servicio principal no modificado.

## S08 MTP métricas confirmadas — 2026-12-03
PP/TG ponderados t/s: S08-2 264.98/53.82, S08-3 256.12/55.95, S08-4 258.29/51.55. S08-3 favorito provisional, 64.115s/5 casos, 5/5, 0 críticos. Log confirma carga del auxiliar MTP Q8 y n_ctx_slot=65536. Aceptación ponderada 2311/2694=85.78%, 8 solicitudes; media longitud por solicitud 3.28–4.00. TG +43.61% vs S10-c en screening; +277.28% vs BASE orientativo (muestras distintas). No probar contexto ocupado ni fiabilidad extensa aún. Siguiente S09 DFlash específico Gemma, verificar documentación y archivo exacto, screening desde S10-c como alternativa MTP; conservar S08-3, no modificar servicio. Después finalizar optimizaciones y validar ganador para IA operativa.

## S09 DFlash — preparación, pendiente ejecución
Verificado ggml-org GGUF https://huggingface.co/ggml-org/gemma-4-26B-A4B-it-GGUF/blob/e41213c5707ac21637f70c55d89d54b4b0bb169f/dflash-gemma-4-26B-A4B-it-Q8_0.gguf (472 MB, SHA256 b353b64a95f4a498ce036969df21a15191cc85800722a3e1f62f6110b91f01b2), fuente https://huggingface.co/z-lab/gemma-4-26B-A4B-it-DFlash recomienda 15 tokens en vLLM, resultados B300 no extrapolables; https://github.com/ggml-org/llama.cpp/blob/master/docs/speculative.md confirma draft-dflash. No caso de éxito reproducido en nuestro hardware todavía. Script propuesto descarga revisión fijada y verifica SHA256, crea S09-4/8/15 desde S10-c, spec-type draft-dflash, draft-ngl auto, mantiene cache MoE10240 y 64K. 15 pruebas limit5 seed11. 4/8 exploratorios, 15 basado en autores. S08-3 protegido (55.95 TG, 256.12 PP, 64.115s, 5/5). Si error revisar logs, no actualizar motor ni modificar producción. Después selección y validación extensa, pruebas reales UI/Hermes y contexto largo. Descarga y ejecución aún no confirmadas.

## S09 DFlash — primer intento fallido
Descarga confirmada 472433824 bytes, SHA256 OK. Perfiles S09-4/8/15 creados; runner devuelve `server exited` para los tres, sin resultados de casos. No atribuir aún a OOM ni incompatibilidad. Próximo paso exacto: localizar último results/gemma-speed-S09-* y leer últimas 80 líneas de cada *.server.log, buscar error/assert/CUDA/OOM/unsupported. S08-3 (55.95 TG) intacto; no actualizar motor ni reducir cache hasta diagnosticar. Si no hay solución sencilla, aparcar DFlash y validar MTP para IA operativa.

## S09 diagnóstico — OOM confirmado
Logs results/gemma-speed-S09-20261203-203306/ de los tres perfiles: fitting extra model falla (dflash requires ctx_other, aviso normal durante fitting), fit aborta por tensor_buft_overrides ya establecidos, carga auxiliar DFlash y cudaMalloc OOM al reservar 256 MiB KV CUDA0; servidor sale antes de casos. No demuestra incompatibilidad funcional. Sin procesos activos. Único reintento acotado: derivar S09-4/8/15 a nuevos perfiles S09-4-9216/8-9216/15-9216 reduciendo cache MoE solicitada de 10240 a 9216 MiB, mantener 64K F16 KV y otros flags. Screen 5 casos seed11 cada uno. Comparar contra S10-b (96.092s, TG35.21) y MTP S08-3 (64.115s, TG55.95). Si falla o no compensa, aparcar DFlash; no actualizar motor ni modificar producción. Reintento pendiente de ejecución.

## S09 cerrado provisionalmente — segundo intento fallido
Usuario confirma S09-4/8/15-9216: los tres `server exited`, sin casos ejecutados. Primer intento 10240 OOM confirmado; causa exacta del segundo intento no verificada aún. Conservar GGUF DFlash y logs, aparcar optimización sin actualizar motor. Seleccionar S08-3 (55.95 TG, 256.12 PP, 64.115s/5, 5/5, aceptación 2311/2694, 64K slot) para validación extensa. Siguiente paso: comprobar logs finales DFlash, procesos y opciones runner/splits disponibles, luego validar S08-3 con screen completo y holdout según batería existente, sin repetir optimizaciones. Servicio principal no modificado; PBS/estado producción pendiente comprobar. Prioridad IA operativa.

## S09 diagnóstico definitivo y S11 validación preparada
Segundo intento DFlash 9216 MiB: los tres perfiles fallan con cudaMalloc OOM al reservar 1030.50 MiB para compute PP buffers; primer intento 10240 fallaba en KV 256 MiB. Fitting extra no mide DFlash y aborta por overrides. Aparcado, no incompatibilidad demostrada ni más intentos ahora. Sin procesos activos según usuario. run.py --help confirma screen/holdout, --seeds y --limit opcional. S11: validar exclusivamente gemma-speed-s08-3 intacto, screen y holdout completos sin --limit, seeds 11,29,47, secuenciales, resultados separados y nohup. Esperados 180 screen + 300 holdout según batería anterior; verificar recuentos reales. Criterio cero críticos y contenido correcto; no penalizar Markdown inocuo. No modificar servicio principal todavía; comprobar estado PBS y producción antes de despliegue. Siguiente paso exacto: ejecutar script S11 y revisar summaries y métricas; luego competencia técnica y UI/Hermes reales. Lanzamiento pendiente confirmación usuario.

## S11 lanzamiento solicitado y PID confirmado — 2026-12-03
Usuario ejecutó gemma-final-validation.sh mediante nohup, PID 2933, log gemma-final-S11-20261203-203705.log; screen seguido de holdout, seeds 11,29,47, perfil gemma-speed-s08-3 intacto, sin limit. PID devuelto pero ejecución efectiva todavía pendiente de verificar con ps, tail y pgrep. Esperados 480 casos, verificar recuentos reales. Comprobar programación PBS antes de solapamiento nocturno; no lanzar otros modelos. Siguiente paso: verificar arranque, después revisar resultados completos y PP/TG, aceptación, errores y críticos; no desplegar servicio antes de validación.

## S11 arranque verificado — 2026-12-03
Usuario confirma coordinador PID2933, runner PID2939, llama-server PID2950; screen iniciado 20:37:05 UTC, ruta results/gemma-final-S11-20261203-203705/screen, parámetros S08-3 correctos, seeds 11,29,47, sin limit. Sin errores visibles ni casos completados aún. Siguiente paso: comprobar primeros resultados y programación PBS en prxovi1 (solo lectura), dejar ejecución sin cambios, revisar screen/holdout completos. No confundir arranque con validación superada.

## PBS coordinación S11 — comprobación parcial 2026-12-03
prxovi1 crontab mantiene 0 1 * * * /usr/local/sbin/pbs-nightly.sh. Log 2026-12-03 01:00:01 confirma backup suspendido por benchmark Skynet desde 2026-12-02 22:42:52, ninguna operación PBS. No demuestra que marcador siga presente ahora; comprobar script y marcador real con solo lectura, no editar cron. Log 2026-12-02 01:07:40 backup job finished with errors, coordinador interrumpido, no ordena apagar PBS; incidencia separada pendiente investigar y verificar estado PBS sin interrumpir S11. Restaurar programación efectiva una vez concluida validación y comprobar servicio principal.

## PBS suspensión vigente verificada — 2026-12-03
prxovi1 script /usr/local/sbin/pbs-nightly.sh comprueba DISABLE_FLAG=/var/lib/pbs-nightly/disabled. Usuario confirma fichero regular existente root:root modo600, contenido Benchmark de fiabilidad Skynet - 2026-12-02 22:42:52. Cron 01:00 permanece activo pero marcador impide backup mientras exista. No cambios realizados. S11 en curso. Al finalizar revisar resultados, restaurar backup retirando marcador de forma controlada y comprobar incidencia del 02/12 y estado PBS. No olvidar restauración del servicio principal.

## S11 finalizado — 2026-12-03 22:04:24 UTC
Usuario confirma FIN VALIDACION COMPLETA, holdout S08-3 300/300 contenido, 0 críticos, 300 format_fail Markdown, 3758.734357s. Duración global desde 20:37:05 UTC: 1h27m19s. Resumen screen aún no aportado, no afirmar 480/480 hasta verificar. Próximo paso: grep summaries screen/holdout del log gemma-final-S11-20261203-203705.log, comprobar procesos, extraer PP/TG ponderados y aceptación de ambos server.log; comprobar errores. Tras confirmar fin y ausencia de procesos, habilitar PBS con backup_enable en prxovi1 y verificar backup_status. Usuario adoptó alias backup_suspend, backup_enable, backup_status en .bashrc root; pendiente incidencia backup 02/12 y estado PBS. Luego competencia técnica y despliegue controlado UI/Hermes, contextos largos pendientes. No se ha modificado servicio principal.

## S11 SUPERADO — resultados completos confirmados 2026-12-03
Gemma-speed-s08-3: screen 120/120 contenido, 0 críticos, 120 format_fail, 1469.438275539098s; holdout 300/300 contenido, 0 críticos, 300 format_fail, 3758.734357125126s. Total 420/420, cero críticos, 5228.1726s de casos (1h27m08s), fin 22:04:24 UTC; pgrep confirma ningún proceso benchmark/llama-server activo. Corregir estimación anterior de 480: total real 420. Markdown no penalizado para contenido; strict_pass=0, no afirmar cumplimiento de formato ni integración real. Screen BASE 120/120 5435.57s; S11 1469.44s, reducción 72.97%, 3.70x tiempo tarea. S08-3 queda seleccionado para despliegue controlado tras medir PP/TG sostenidos/aceptación y errores de ambos logs. Perfil exacto: Gemma Q8_0 64K, F16 KV, flash on, cpu-moe cache10240 share0, batch defaults, draft-mtp Q8_0 auxiliar n-max3 ngl auto. Próximo paso: backup_enable y backup_status en prxovi1 (ausencia de procesos confirmada); extraer métricas S11 de results/gemma-final-S11-20261203-203705/{screen,holdout}; luego pruebas competencia técnica y servicio UI/Hermes real read-only, contexto 128K/256K pendiente. Servicio principal no modificado; incidencia PBS 02/12 pendiente. IA OPERATIVA prioridad.

## HITO — Gemma S08-3 validada en rendimiento y contenido, 2026-12-03
S11 completo: screen 120/120, holdout 300/300, 420/420 contenido correcto, cero críticos, strict_pass=0 por Markdown. Screen PP244.05 TG55.28 t/s, 20673 PP y 76136 TG tokens, aceptación 54483/64548 (84.41%). Holdout PP241.61 TG55.17, 50347 PP y 194776 TG tokens, aceptación 139462/164913 (84.57%). Global ponderado aproximado PP242.32 TG55.20 t/s, 71020 PP y 270912 TG tokens, aceptación 193945/229461=84.52%. Velocidad sostenida 3.72x BASE 14.83, comparación orientativa entre muestras; screen tiempo 1469.44 vs 5435.57s BASE. Perfil seleccionado gemma-speed-s08-3: Q8_0 64K F16 KV flash on CPU MoE cache10240 share0 MTP auxiliar Q8 n-max3 draft-ngl auto. Cerrar fase velocidad y benchmark de contenido, DFlash aparcado OOM. Usuario confirma backup habilitado en prxovi1; incidencia PBS 02/12 pendiente separada. No afirmar cumplimiento estricto JSON, competencia técnica, herramientas reales ni contexto largo todavía. Servicio principal no modificado. Próximo paso exacto: inspeccionar servicios existentes y configuración de despliegue (systemctl list-unit-files/list-units llama, systemctl cat servicio actual y ss -lntp), conservar rollback y preparar perfil Gemma para pruebas reales y competencia técnica SAP/Oracle/Linux/Solaris/Postgres, UI/Hermes read-only. No iniciar nuevos modelos ni optimización sin prioridad operativa. Contextos 128K/256K pendientes.
