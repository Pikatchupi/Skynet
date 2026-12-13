# 2026-12-13 — Cierre de selección de modelos y paso a fuentes

Decisión acordada con el usuario: cerrar esta fase de selección, conservar B15-D como referencia principal provisional, SW02 como alternativa rápida, SW03 para investigación compleja y S11 como reserva. No declarar ningún perfil apto para producción ni certificación SQL. No iniciar nuevos benchmarks de modelos, conversiones, actualizaciones de motores ni Swift/Strata salvo evidencia nueva de valor material. Separar operación de laboratorio; radar tecnológico diario, contrastado con inventario y resultados, sin instalaciones automáticas.

## Ronda 2 (12–13 diciembre)

Runner versionado: [research-round2-20261212.py](research-round2-20261212.py), commit bd1cd27. Artefactos host /root/skynet-research-batch/20261212T212753Z. Repetición exclusiva C10 /root/skynet-research-batch/20261213T000510Z, runner /root/skynet-research-round2-c10.py. Primera ronda: 17 respuestas completadas, L10-B G02 timeout 1200s y tres START_ERROR C10 por JSON de --chat-template-kwargs desprovisto de comillas al reconstruir ExecStart; corregido usando argv archivado y puertos 8119–8121, C10 3/3. Resultado consolidado 20/21 completadas; conservar fallos originales. No interpretar cero reasoning_tokens de Gemma como falta de razonamiento: los campos reasoning/reasoning_content en sesiones sí tienen texto.

| Perfil | G01 s | G02 s | G03 s | Total s | Resultado documental provisional |
|---|---:|---:|---:|---:|---|
| B15-D | 152.522 | 97.541 | 97.264 | 347.327 | Parcial / Parcial / Correcto |
| S11 | 61.432 | 107.412 | 42.188 | 211.032 | Parcial / Parcial / Parcial |
| C10 | 89.060 | 80.457 | 53.715 | 223.232 | Parcial / Parcial / Crítico |
| N11-T | ~418 | ~1016 | ~516 | ~1950 | Parcial / Parcial / Correcto |
| L12-B | 986.293 | 465.634 | 131.922 | 1583.849 | Parcial x3 |
| N12-E | 229.924 | 198.279 | 158.811 | 587.014 | Deficiente / Parcial / Parcial |
| L10-B | 200.225 | 1200.471 timeout | 102.996 | 1503.692 | Parcial / Timeout / Deficiente |

B15-D: 302893 input, 30181 output, 22561 reasoning, 16 API calls, 20 tool calls. S11: 129751/20434/13251, 10 API, 11 tools. C10: 18534/6797/0 reportados, 5 API, 2 tools; G03 sin búsqueda y zdb -S incorrectamente presentado como escaneo checksum. G01 error de reset de pg_stat_io; G02 secuencia sin RFS/thread/incarnation. B15-D G01 ORDER BY aritmético con alias no válido; G02 filtro RFS incompleto; S11 G01 round(double precision, integer), G03 -vv fuera de versión. N11-T y L12-B compresiones/latencia excesivas; no repetir.

## Swift Qwen4 (13 diciembre)

Modelo ukisai/Swift-Qwen4-35B-A3B, GGUF Q4_K_XL (dos shards 24719106016 y 11520258240 bytes), ambos tamaño y SHA256 Git LFS verificados. /mnt/modelos/gguf/Swift-Qwen4-35B-A3B/Q4_K_XL/. Conversor local Basalt-Ada 0.7.2, venv /root/skynet-lab/venvs/swift-convert con regex; --gguf shard1 --compat-bf16 --no-vision --name SW01-Swift-Qwen4-35B-A3B. Dry-run y verify OK, 1022 tensores, 0 differ, 0 copied, 12 secciones, 36844681733 bytes, HC8 presente, Engram IQ4_NL propio. El conversor excluye blk.40 MTP; aviso genérico de packs autoconvertidos más lentos. Base /mnt/modelos/basalt/swift/Swift-Qwen4-35B-A3B-Q4_K_XL.basalt. Copia independiente con --drafter /mnt/modelos/basalt/dflash2-experiments/basalt-final-20261212T104324Z/drafter --into pack --undo-dir /mnt/modelos/basalt/swift/UNDO-DFlash2. Drafter RadixArk/Qwen4-35B-A3B-Dflash2 ya descargado, 790326352 bytes. Pack final /mnt/modelos/basalt/swift/Swift-Qwen4-35B-A3B-Q4_K_XL-DFlash2.basalt, 37404630203 bytes, 13 secciones. B15-D intacto. Referencias: https://huggingface.co/ukisai/Swift-Qwen4-35B-A3B-GGUF y https://huggingface.co/ukisai/Swift-Qwen4-35B-A3B-Basalt . No asumir compatibilidad de los packs publicados Blackwell con Ada.

Runner /root/skynet-research-swift.py derivado de round2: perfiles SW02/SW03, sustituye PACK por Swift, condiciones B15-D por ambos SW, ID esperado contiene swift-qwen4-35b-a3b, config única por perfil, reasoning low/xhigh, puertos 8122–8127, idle hasta 8127, sin stop Strata inicial, detener lote ante START_ERROR. Unidad skynet-research-swift, 01:43:30–01:58:32 CET, directorio host /root/skynet-research-batch/20261213T004330Z, export skynet-research-swift-results.tar.gz. 6/6 COMPLETE, route_ok=true, fallback=false, web_search/web_extract, context65536, ID SW01-Swift-Qwen4-35B-A3B. Hermes research max_turns12, budget_warning_ratio .75, run_budget_seconds900 (soft), retries1, recovery0, timeout1200; preservar configuración original; mismos prompts G01–03. No afirmar aislamiento de actividad web huérfana más allá del aislamiento por puertos.

| Perfil | G01 s | G02 s | G03 s | Total s | Input | Output | Reasoning | API | Tools |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| SW02 low | 58.190 | 108.638 | 58.298 | 225.126 | 186938 | 17031 | 11059 | 13 | 14 |
| SW03 xhigh | 171.841 | 155.948 | 139.906 | 467.695 | 358472 | 41523 | 34077 | 17 | 21 |

SW02 vs B15-D -35.2% tiempo y -51.0% tokens razonamiento reportados, no equivalencia de calidad ni generalización. SW03 +34.7% tiempo. DFlash2 efectivo (evaluación previa de logs: TG ponderada 99.90/103.51 t/s, aceptación 63.43/65.65%, máximos contexto 30089/51670; no extrapolar). SW02 parcial x3; SW03 correcto/parcial/correcto. G01 low round(double precision,int) inválido, hit ratio con evictions incorrecto; xhigh corrige cast numeric. G02 low round de intervalo y COMPLETION_TIME mal interpretado; xhigh conclusiones MRP/RFS excesivas y V$ARCHIVE_DEST_STATUS PHYSICAL no identifica necesariamente recepción propia. G03 low límites head_errlog/eventos recientes incompletos; xhigh correcto versión 2.2. Evaluación documental, no consultas ejecutadas. Fuentes: https://www.postgresql.org/docs/18/monitoring-stats.html , https://docs.oracle.com/en/database/oracle/oracle-database/19/refrn/V-ARCHIVED_LOG.html , https://docs.oracle.com/en/database/oracle/oracle-database/19/refrn/V-ARCHIVE_DEST_STATUS.html , https://openzfs.github.io/openzfs-docs/man/v2.2/8/zpool-status.8.html .

## Configuración congelada

B15-D pack /mnt/modelos/basalt/dflash2-experiments/basalt-final-20261212T104324Z/Qwen4-35B-A3B-UD-Q4_K_XL-v3-DFlash2.basalt. Basalt-Ada 0.7.2 /opt/basalt-ada/bin/basalt, config version2, gpu0 max-context65536 kv int8; expert-profile /opt/basalt-ada/data/profiles/qwen4exp-40x256.prof, resident-experts true, pool-workers4, ram-reserve-mib6144, prefill-cpu-share0.6, spec8, ple-io ram, vram-reserve-mib1024, drafter dflash2; serve --config ... --max-running 1 --health-loading 503. SW02/SW03 mismo motor/config salvo pack/ID/esfuerzo. S11 Strata engine0.1.79, GSQ-RCO IQ3_XXS, 64K, MTP on, drafting mtp, parallel1, vision off, loop off, effort low, tune skip. No cambiar perfiles ni pesos. Swift Strata GSQ-RCO aplazado, referencia https://www.youtube.com/watch?v=wfkgbDBvuIQ . No iniciar SW04–06.

## Siguiente sesión: dar información fiable a los candidatos

1. Internet primero: inventariar configuración efectiva de Hermes research y código/proveedores nativos de la versión instalada, revisar trazas G01–03 existentes (en especial truncado de documentación larga, reintentos, extractos y paginación). Exa keyless en uso; fallback Parallel observado; SearXNG y OpenSERP ya investigados, no repetir sin nueva evidencia. Investigar capacidades nativas y alternativas keyless o locales, extracción de páginas largas por secciones, URLs y procedencia, límites reales; sin APIs de pago obligatorias ni escribir un nuevo agente. Comparar alternativas solo con casos discriminantes y salida de herramientas, no empezar por otra batería de modelos.
2. Material local después: conservar Haystack/OpenSearch, corpus, BGE-M3/reranker e índices ya construidos; exponer recuperación documental como herramienta nativa/MCP de Hermes si el contrato lo permite. Reutilizar resultados previos, no reindexar ni rediseñar pipeline por defecto. Verificar evidencia relevante, versiones, páginas vecinas y documentación extensa.
3. Investigación combinada: web-only, local-only, ambos, fuentes contradictorias y follow-up; medir cobertura, evidencia, latencia y exactitud, abstención y continuidad. Comparar B15-D/SW02/SW03 solo cuando las fuentes estén controladas y haya pregunta decisiva.
4. UI/agent: integrar herramientas nativas en chatbot y agente, permisos mínimos/read-only, no enviar secretos ni datos internos a buscadores; revisión antes de acciones y aceptación real DBA/Sysadmin/SAP. Mantener rollback.
5. Radar separado: probar novedades solo si solucionan una limitación actual, evidencia primaria, compatibilidad Ada y esfuerzo acotado, ventaja material; no bloquear Skynet operativo.

Este checkpoint recoge los resultados de conversación y exports locales; no contiene los archivos brutos ni el runner Swift local completo. No se ha modificado infraestructura ni ejecutado nuevas pruebas en este cierre.


## Backlog — 13/12/2026, después de la validación RAG

Usuario autoriza registrar (no ejecutar ahora) una prueba acotada de Swift-Qwen4-35B-A3B con Strata y cuantización GSQ-RCO, a raíz del vídeo https://www.youtube.com/watch?v=WUuyd9B8v7s (transcripción aportada: Swift, DFlash frente a MTP, KV INT8, contexto anunciado de 1M, 80.7 t/s tras ~153K tokens en RTX3060 12GB/64GB DDR4). Variante exacta, motor, disponibilidad del pack y configuración deben verificarse en fuentes primarias antes de probar; no consta incompatibilidad previa de Swift con Strata, fue aplazado. Comparar contra B15-D y SW02/SW03 ya medidos, con mismas preguntas, herramientas, contexto inicial 65536 y criterios de exactitud, evidencia, latencia, razonamiento y memoria. Contexto 1M queda como evaluación separada y condicional, no requisito. No repetir optimizaciones anteriores ni descargar/convertir modelos ahora. Prioridad absoluta: completar K17 de 44 manuales, indexación y aceptación QMD/Hermes/B15-D; aplazar reparaciones de PDF y nuevas pruebas de modelos. K17 en ejecución, último registro aportado 27/44 convertidos, 0 fallos, PostgreSQL 14.25 en curso. No cambios en infraestructura.
