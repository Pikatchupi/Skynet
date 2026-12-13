# SKYNET — Punto de recuperación maestro K22
**13 de diciembre de 2026, cierre de selección funcional.**
**Estado: arquitectura seleccionada y probada por componentes, no aceptación de producción.**
Este es el punto de entrada para retomar el proyecto en cualquier sesión o reconstruirlo sin repetir la investigación. Complementa el historial; en caso de discrepancia con planes anteriores, prevalecen los resultados y decisiones posteriores de este documento. Conservar los fallos, resultados y alternativas, no solo el ganador.

## 1. Objetivo y decisiones congeladas

Asistente técnico conversacional para diagnóstico Oracle, PostgreSQL, Solaris y otros sistemas. Respuestas útiles, progresivas, verificadas con documentación oficial de la versión solicitada; distinguir hechos, hipótesis y desconocimiento. Consultas de lectura antes de cambios, sin ejecución automática sobre producción. La recuperación de evidencia, su cobertura, el razonamiento, la validez SQL y el transporte se evalúan por separado. Usar Hermes como único agente y su ciclo nativo de herramientas/sesión; no desarrollar otro agente, otro indexador, otro buscador ni un orquestador RAG. Adaptadores *offline* de PDF sí permitidos cuando una extracción nativa no basta, incluso por manual, con auditoría y fuente intacta. No hacer reparaciones puntuales antes de validar arquitectura: se completó el ciclo de los 44 PDF, y la fase de fidelidad se abordará tras el diseño de reconstrucción.

Decisión K22: mantener el entorno anterior intacto, preparar instalación limpia en paralelo, congelar las versiones/configuraciones ganadoras, recuperar y respaldar pruebas y artefactos, mejorar biblioteca, ejecutar aceptación comparativa. Nada de eliminar contenedores, servicios, modelos, backups o índices por ahora. Radar de novedades separado; ninguna actualización automática. No declarar 100% de fiabilidad por una batería pequeña. Una alternativa se promueve solo con mejora material medida.

## 2. Mapa físico y lógico

| Ubicación de laboratorio | Función y situación |
|---|---|
| prxsky1 | Proxmox VE, Ryzen 9 7900, 192 GB RAM, RTX 4060 Ti 16 GB; ejecución de runners systemd transitorios y evidencias /root/skynet-research-batch |
| CT250 192.168.0.164 | Inferencia B15-D Basalt-Ada 0.7.2 (puerto de ensayo 8134), modelos en /mnt/modelos; otros motores/modelos se conservan como referencia |
| CT251 192.168.0.165 | Hermes Agent v1.0.0, commit 2e0157dd9307, QMD 2.9.0 aa247d0 en laboratorio aislado, Node v24.24.0, Chromium local |
| CT255 192.168.0.170 | Repositorio /opt/skynet-repo, biblioteca PDF /opt/haystack/library, conversión offline PyMuPDF 2.2, Haystack/OpenSearch históricos |
| CT256 192.168.0.171 | BGE-M3 + TEI 1.8.2, CPU FP32 6381 para consulta, GPU FP16 6380 (6381 temporalmente para ingestión exclusiva) |
| CT259 192.168.0.173 | Forage 1.4.2, API local autenticada 3672 compatible Firecrawl; selección web previa W09-E |
| CT102 / CT257 / VM254 | SearXNG / Open WebUI / RAGFlow históricos, no elegidos como nuevo RAG; no destruir |
| GitHub | Pikatchupi/Skynet, main, fuente de runners, resultados resumidos y decisiones; los binarios y datos del servidor NO están copiados a Git |

Flujo: interfaz por decidir (chat y consola con permisos diferentes) → Hermes → B15-D. Hermes puede consultar QMD por MCP para documentación local y web_search/web_extract nativos para documentación pública; Chromium nativo para DOM cuando proceda. QMD usa colecciones versionadas, FTS/BM25 y BGE-M3 remoto; PDF → Markdown estructurado → bundles → processor nativo QMD → índice. Forage es backend web local elegido y validado en W09-E; no confundirlo con Exa MCP ni afirmar que K21-C usó Forage sin cotejar su journal. La coexistencia y selección autónoma de local/web/mixto quedan pendientes en el despliegue integrado.

## 3. Inferencia ganadora: congelar B15-D

Fuente exacta: [selección de modelos](../benchmark/SELECTION-CHECKPOINT-20261213.md), runner [K21-C](../benchmark/qmd-k21c-native-web-ha-20261213.py) y [K11](../benchmark/local-knowledge-k11-20261213.py).
Pack CT250: `/mnt/modelos/basalt/dflash2-experiments/basalt-final-20261212T104324Z/Qwen4-35B-A3B-UD-Q4_K_XL-v3-DFlash2.basalt`.
Binario `/opt/basalt-ada/bin/basalt`, working directory /opt/basalt-ada. Basalt-Ada 0.7.2. ID HTTP exacto `Qwen4-35B-A3B UD-Q4_K_XL MTP vision`; la etiqueta MTP no describe el drafter: la configuración efectiva usa DFlash2. Conservar pack, drafter, expert profile, binario/librerías, conversor, versiones CUDA/driver y hashes originales. SHA del pack completo y versión runtime efectiva requieren inventario de host; no inventarlos. Perfil probado:

```json
{
  "version": 2,
  "models": [{
    "model": "/mnt/modelos/basalt/dflash2-experiments/basalt-final-20261212T104324Z/Qwen4-35B-A3B-UD-Q4_K_XL-v3-DFlash2.basalt",
    "gpu": "0", "max-context": 65536, "kv": "int8"
  }],
  "engine": {
    "expert-profile": "/opt/basalt-ada/data/profiles/qwen4exp-40x256.prof",
    "resident-experts": true, "pool-workers": 4,
    "ram-reserve-mib": 6144, "prefill-cpu-share": 0.6,
    "spec": 8, "ple-io": "ram", "vram-reserve-mib": 1024,
    "drafter": "dflash2"
  },
  "server": {"host": "0.0.0.0", "port": 8134}
}
```

Arranque de laboratorio: `basalt serve --config <config.json> --max-running 1 --health-loading 503`, con KillMode=control-group, LimitMEMLOCK=34359738368, LD_LIBRARY_PATH=/usr/local/cuda-13.5/lib64 y PATH del runner. Base URL Hermes http://192.168.0.164:8134/v1, provider custom, reasoning low, contexto verificado por /models y /health loaded=true. Un solo modelo/GPU, sin TEI GPU concurrente. Puerto y binding son de laboratorio, no publicar API sin controles. Runners esperan endpoint listo y verifican modelo/contexto/ruta; abortan ante memoria disponible host <12GiB o CT250 <4GiB en dos muestras. No matar procesos ajenos.

B15-D ronda2 investigación: 347.327s tres casos, 22561 reasoning tokens, calidad 1 correcto/2 parciales; no certificar SQL. SW02 Swift Basalt low 225.126s (3 parciales), SW03 xhigh 467.695s (2 correctos/1 parcial), ambos 3/3 completados y pack verificado; S11 Strata reserva. Mantener sin nuevos ensayos. Swift GSQ-RCO + Strata + DFlash2 queda backlog separado, verificar receta y disponibilidad antes de usarla; 1M contexto no es requisito. Gemma y llama.cpp anteriores, GPT-OSS, LFM y otros resultados quedan históricos, no borrar.

## 4. Hermes: configuración y problema resuelto

Launcher CT251 `/root/.local/bin/hermes`, código `/root/.hermes/hermes-agent`, perfil `/root/.hermes/profiles/research/config.yaml`; entorno Python 3.14.9 registrado `/root/.hermes/installs/8a4017c4cabfe15f/environments/eb6de8d117064886b83d4e0383aee102/venv/bin/python3.14` (ruta de instalación puede variar). Usar launcher oficial, no congelar venv obsoleto. SDK Firecrawl instalado con `hermes pm install --extra firecrawl`, versión 4.53.2; no activar lazy installs ni instalar a mano.
Configuración experimental común:

```yaml
tools:
  tool_search:
    enabled: "off"
agent:
  max_turns: 12
  budget_warning_ratio: 0.75
  run_budget_seconds: 900
  api_max_retries: 1
  auto_recovery_cycles: 0
```

CLI de ensayo (no receta de despliegue permanente): `hermes -p research --provider custom -m "Qwen4-35B-A3B UD-Q4_K_XL MTP vision" --reasoning low --ignore-rules -t qmdpilot --usage-file <ruta> -z <prompt>`. Para web `-t web`, para seguimiento añadir `--resume <session_id>`. Timeout exterior 1200s. El runner conserva y restaura YAML original; no asumir que research o default quedan configurados en B15-D al terminar. `--ignore-rules` deshabilita instrucciones/memoria/skills automáticas: K14 guía derivada de skill oficial fue añadida al prompt de prueba, no afirmar que skill nativa estaba cargada. En producción integrar las pautas por mecanismo nativo y validar sin ese prompt de benchmark. Las restricciones del prompt no son seguridad; usar conjuntos de herramientas y permisos reales. No habilitar terminal/files con escritura al chatbot documental por comodidad.

**Fallo de integración crítico aprendido:** registro MCP en proceso de preflight ≠ herramientas del gateway activo. K21-B perdió tools al recuperar sesión antigua; K21-B1 perdió todas las tools incluso en sesión nueva. En B1: inbound 20:03:51.150 UTC, reconciliación 20:03:51.591 (441ms después). El gateway sincroniza periódicamente. B2/B3 corrigen procedimiento: esperar evento nuevo de reconciliación del gateway research con qmdpilot antes de iniciar sesión, conservar misma ruta y configuración MCP durante toda la cadena, verificar tool_names exportados, session_id e historial y nuevas llamadas reales. Espera de guardia hasta150s, cada3s; si no está listo abortar antes de GPU. No tocar código Hermes ni recrear historial. En despliegue estable utilizar comprobación de readiness real, no depender necesariamente de un nuevo evento si el servidor ya está registrado. El primer fallo B de sesión antigua no se ha aislado independientemente. Ver [código upstream de refresh](https://github.com/NousResearch/hermes-agent/blob/2e0157dd9307/gateway/session_policy_refresh.py). No repetir B/B1 sin nueva hipótesis.

## 5. Conocimiento local: de los PDF al índice reproducible

CT255 fuente `/opt/haystack/library`; entorno `/opt/haystack/experiments/qmd-structure/venv` con pymupdf==2.2, CPU. K17 proceso independiente por PDF, SHA-256 original, sin OCR/remoto; API nativa:
```python
cd = doc.to_chunks(max_tokens=400, min_tokens=120,
                   table_mode="preserve", respect_section_starts=True,
                   header_footer_mode="exclude")
chunks = cd.to_dicts(include_tagged=False)
```
Conservar canonical.md, diagnostics.json y agrupar secciones contiguas con mismo section_id. Metadatos de fuente/producto/versión explícita/section/pdf_index_start/pdf_index_end (índice 0-based, no confundir página impresa). ID estable sha256 de JSON [sha original, section_path, primer índice] truncado20 más sufijo de colisión; frontmatter qmd.metadata. Bundles JSON documents(key,markdown) <=500 registros y <8MiB, manifiestos con hashes y review por fuente. No inventar versión desconocida. K17 no certifica fidelidad; encabezado perdido no significa texto ausente. Auditorías detectan headings, páginas, ORA y tablas degeneradas, no garantizan todas las columnas.

K17 salida CT255 `/opt/haystack/experiments/qmd-structure/k17-library-20261213-163713`, 44/44 PDF, 42.273 páginas, 118.805 registros, 262 bundles, 0 fallos/duplicados, 44 marcados revisión, 6675.263s. Preservar inventory.json, progress.json, summary.json, todas las carpetas por manual. Conversión total CPU aceptable; no reparar durante prueba funcional.

K18 copia independiente a CT251, processor nativo de colección QMD (no indexador propio), pass-through de bundles, normalización explícita de producto/versión solaris y oracle-fmw, colección según versión, update nativo. Ver [PROCESSORS.md v2.9.0](https://github.com/tobi/qmd/blob/v2.9.0/docs/PROCESSORS.md). K18 PASS: 118805/118805 cuerpos normalizados con hash y colección verificados mediante SQLite de lectura; no faltantes, no discrepancias, quick_check ok; 162.721s, índice inicial 691019776 bytes sin embeddings. Piloto completo CT251:
`/opt/skynet-qmd-lab-v1/k18-library-20261213-193035`.

| Colección | Registros |
|---|---:|
| oracle-11-2 | 8818 |
| oracle-12-2 | 14107 |
| oracle-19c | 51014 |
| oracle-fmw-12-2-1-3-0 | 1887 |
| postgresql-14-25 | 7359 |
| postgresql-15-20 | 7496 |
| postgresql-16-16 | 7524 |
| postgresql-17-12 | 7738 |
| postgresql-18-7 | 7880 |
| solaris-11-3 | 1889 |
| solaris-unknown | 3093 |
| **Total** | **118805** |

Preservar directorio entero: index.sqlite, config/index.yml, sources/, processor.mjs, source-manifest.json, expected-collections.json, cache/ y results/. No copiar SQLite activo a ciegas: usar parada controlada del escritor o backup consistente comprobado. No sustituir rutas con directorio por defecto de QMD; revalidar referencias absolutas al migrar.

## 6. Embeddings y configuración QMD

TEI BAAI/bge-m3 1024d (CT256 /opt/tei/models/bge-m3), API CPU FP32 http://192.168.0.171:6381/v1; config models.embed = `http://192.168.0.171:6381/v1#/opt/tei/models/bge-m3`, embedOptions.revision = `tei-bge-m3-1.8.2`. Preservar modelo local, revisión/hash devuelto por /info y units tei-cpu.service / tei-gpu.service. No descargar nuevos pesos por defecto.

K19 usa GPU FP16 exclusivamente durante la indexación en el mismo puerto mediante drop-in runtime /run/systemd/system/tei-gpu.service.d/99-skynet-k19.conf; verifica GPU libre, 10GiB disco, modelo idéntico y paridad coseno >=0.999 en tres textos, restaura CPU con trap y verificación. Primer intento default30 minutos: 109344 vectores, 15758 contenidos pendientes, sin pérdida del progreso. Reanudado con `qmd embed --timeout 120` (minutos), sin force ni reindex; completado y CPU restaurada. Resultado definitivo **126507 vectores, 118805 documentos, 11 colecciones, sin Pending, quick_check ok**. QMD puede devolver RC0 con embeddings fallidos: exigir cobertura y recibo PASS. CPU default batch había superado timeout HTTP fijo30s en K15F; CPU `--max-docs-per-batch 1` funcionó; GPU default batch funcionó. No repetir K19 sobre índice ya completo: su guardia lo rechaza.

Entorno aislado probado (CT251; mismo índice para CLI/MCP):
```bash
LAB=/opt/skynet-qmd-lab-v1
PILOT=$LAB/k18-library-20261213-193035
export PATH="$LAB/runtime/node-v24.24.0-linux-x64/bin:/root/.local/bin:/usr/local/bin:/usr/bin:/bin"
export QMD_CONFIG_DIR="$PILOT/config"
export XDG_CONFIG_HOME="$PILOT/config"
export XDG_CACHE_HOME="$PILOT/cache"
export INDEX_PATH="$PILOT/index.sqlite"
export QMD_FORCE_CPU=1
"$LAB/app/node_modules/.bin/qmd" status
```
K18/K19 usaron XDG_CONFIG_HOME=$PILOT; K21 usa $PILOT/config; QMD_CONFIG_DIR e INDEX_PATH explícitos coinciden y son imprescindibles. MCP stdio name qmdpilot, command = $LAB/runtime/node-v24.24.0-linux-x64/bin/node, args = [ruta CLI QMD, mcp], env anterior, timeout45 y connect_timeout45 (deprecated, no cambiar en reproducción). Siete tools: query/get/multi_get/status/metadata/list_resources/read_resource con prefijo mcp__qmdpilot__. K21 usa CLI de copia temporal **parcheada**, no binario original. No registrar una ruta temporal borrada como configuración estable.

## 7. QMD: navegación y parche que sí funcionaron

Problema K13-D/E: búsqueda de identificador entre comillas obtiene los mismos candidatos pero snippet incorrecto; extractSnippet usa split por espacios y conserva comillas, todas líneas puntúan0. Ver PR upstream [tobi/qmd#1147](https://github.com/tobi/qmd/pull/1147) y prueba K13H. Parche candidato conserva rama sin comillas, prioriza frase literal con límites > normalizada > palabras; tres funciones. Original dist/store.js SHA256 fe52319fad22f35114facd1808253908dfcc69faf8343bc33e3ab7449aa2b824, candidato 3601654db4fb43b107b2989d384813cf5c84603fe29a4d6cf93836fb36e270d2. K13H 43 unit +20 CLI +10 MCP query +10 get =83/83. Se copiaba paquete completo en sibling temporal de @tobilu, verificaba hashes y node --check; original intacto y copia eliminada al terminar. **No se ha aplicado parche permanente**. Verificar solución upstream antes de decidir empaquetado estable; mantener candidato reproducible si falta. No duplicar motor. K13I con parche solo aún falla L04 por límite de iteraciones; K14 guía de navegación necesaria.

Pauta probada K14/K21: identificar requisitos de evidencia antes de buscar; identificador técnico conocido → lex exacto, colección adecuada, hasta3 candidatos, get del pasaje definitorio (no referencia cruzada ni TOC); conceptos → búsqueda tipada lex/vec e intent de un objetivo, sin mezclar entidades. Independientes en paralelo cuando procede. rerank=false, sin expansión automática o modelos auxiliares de recuperación; get con fromLine/maxLines explícitos <=100, ampliar solo intervalo necesario. Comprobar columnas literalmente, tipos y condiciones de unión; citar fuente/versión/índices PDF y límites; sin hits no prueba inexistencia universal, sin versión no sustituir; terminar cuando evidencia suficiente. El modelo puede localizar secciones bajo headings incorrectos mediante búsqueda adicional de sección/columnas. Evitar navegación lateral, recursos/portadas/estado innecesarios. No imponer reglas por código Oracle concreto. Esta es guía experimental adaptada de skill oficial, no un nuevo agente.

Evidencia comparativa: K15F 5 bloques planos vs77 secciones, misma fuente y embeddings, todos top5, get totales60589 vs10928 chars (-82%). K16A 4 preguntas pareadas, 8/8 complete; flat144.191s vs estructura105.361s, reasoning7803 vs3527; no extrapolar. K16B Oracle Reference2487 páginas, 5621 secciones, 17/3004 headings no reconocidos; K16C 16 contenidos encontrados bajo sección anterior, 1 requiere recuperación; K16E límites exactos en PDF con search_for + find_tables(clip=...) para17/17; candidate offline K16F no ejecutado. Ejemplos: ORA-01552 bajo ORA-01551, V$PARAMETER bajo sección8.107, PG14 pg_stat_activity repartida con palabras concatenadas. Mantener estos fallos como casos de regresión; no afirmar que todos los PDFs están correctos. K20A 52/52 llamadas, top5 lex candidato10/13 (11/13 corrigiendo falso negativo ORA-01078), hybrid10/13, semántico5/13; medias 0.155/0.145/1.414/1.361s respectivamente lex/quoted/hybrid/semantic. Lex primero para códigos; no eliminar embeddings de conceptos.

## 8. Web: conservar lo ya probado, no seleccionar otra vez

[Runbook completo web W01–W09-E](WEB-RESEARCH-ARCHITECTURE-20261213.md). Forage 1.4.2 CT259 Debian13 LXC no privilegiado, 4vCPU/4GiB RAM/1GiB swap/16GiB disco, onboot=0, /opt/forage, Python3.13 venv, usuario forage, forage.service, /etc/forage/config.yaml, /etc/forage/forage.env root-only. Instaladores host /root/skynet-install-forage.sh y /root/skynet-install-forage-resume.sh aún necesitan backup físico. Xvfb :99, Playwright, Chromium, búsqueda Yahoo/Google/Bing/DuckDuckGo, URLs resueltas, idioma en-US, extracción max250000 chars/timeout60, robots=true, targets privados bloqueados, auth=true, no publicar Internet. API /v2/search y /v2/scrape compatible, no todas las opciones soportadas.

Configuración web elegida W09-E (no afirmar que esté persistente hoy):
```yaml
web:
  backend: firecrawl
  search_backend: firecrawl
  extract_backend: firecrawl
  keyless_fallback: false
  keyless_rescue: false
  cache_enabled: false
browser:
  cloud_provider: local
  use_real_profile: false
  executable_path: /root/.hermes/tools/chromium-1254/chrome-linux64/chrome
```
FIRECRAWL_API_URL=http://192.168.0.173:3672 y FIRECRAWL_API_KEY guardadas con save_env_value en research/.env 0600 durante W09-B; no copiar valor secreto a Git. W09-C falló porque gateway antiguo no usaba nuevo entorno de dependencia; reinicio dirigido hermes-gateway.service 10:49:59 UTC, PID113567; W09-E 23.023s, una llamada, journal CT259 POST /v2/search HTTP200, 5 resultados 2 oficiales Oracle19c; ruta y contenido PASS. W08-D extracción y búsqueda nativas aisladas con journal confirmado. W07 Chromium DOM extrae sección 6358 chars de capítulo97746, pero SQL parcial. Browser_exec dependía de toolset terminal en versión probada; no abrir terminal general en chatbot. No usar navegador solo como buscador por defecto (W07-B 12/12 iteraciones, CAPTCHA/403). Exa/DDGS/SearXNG/OpenSERP referencias, no repetir por reflejo. Forage depende de motores públicos, no de API comercial obligatoria.

K21-C: 30.914s, 4 API, 5 tools (2 web_extract, 3 web_search), 340 reasoning, no fallback/auxiliares, COMPLETE. Prompt real HA Core 2026.12.2 solo URL y pregunta de conveniencia; descubre orjson/meteorjson, aviso oficial y Nabu Casa, recomienda actualizar y backup. No pistas previas, no acción ejecutada. Funcional PASS y recomendación sustentada por previews; auditoría detallada CVE/versiones y separación Supervisor/Core pendiente. El recibo web_provider=null solo consultó una clave no suficiente; runbook usa web.backend/search_backend/extract_backend. No demuestra qué proveedor sirvió K21-C: cotejar logs Hermes y CT259 a 20:27:52–20:28:28 UTC antes de atribuirlo a Forage. El W09-E anterior sí lo confirma para esa prueba. No hace falta otra selección de buscador.

## 9. Pruebas y recuperación de evidencias

Fuente de detalle [K17–K22 checkpoint](../benchmark/QMD-K17-K21-CHECKPOINT-20261213.md) y [selección anterior](../benchmark/MODEL-SELECTION-20261211.md).
| Prueba | Resultado | Ubicación |
|---|---|---|
| K21-A | 10/10 complete, 49 API,81 tools,585.75s, revisión provisional8 PASS/2 PARTIAL | host /root/skynet-research-batch/20261213T193808Z |
| K21-B fallo | herramientas perdidas sesión antigua; guardia detiene lote, no repetir igual | host /root/skynet-research-batch/20261213T195548Z |
| K21-B1 fallo | sesión nueva sin tools, sincronización 441ms tarde | host /root/skynet-research-batch/20261213T200304Z |
| K21-B2 | 2/2 complete,7/7 tools,history_verified=true,2+3 nuevas llamadas,42.765s | host /root/skynet-research-batch/20261213T200603Z |
| K21-B3 | 6/6 complete,4/4 seguimiento,60 nuevas llamadas,389.879s total, B03 reutiliza evidencia | host /root/skynet-research-batch/20261213T201331Z |
| K21-C | 1/1 complete,5 tools,30.914s | host /root/skynet-research-batch/20261213T202712Z |
| W09-E | web local Forage route confirmada | host /root/skynet-research-batch/20261213T105007Z |

Sumar wall_s de turnos, no input_tokens acumulados, historial duplicado ni tool_call_count de sesión. K21-B3 B02 compresión auxiliar nativa, continuidad conservada; revisar evidencia de compresión, no certificar retención ilimitada. Todos los runners exitosos restauraron perfil, original QMD intacto; índice sigue en disco, B15-D transitorio se detuvo. No confundir éxito de runner con validez técnica.

K21A: ORA01552 y01078 exactos, V$ROLLSTAT 19 columnas y V$UNDOSTAT21, PG14 pg_stat_activity22, V$PARAMETER19, PG18 aislamiento, Solaris zonas, abstención ORA99999 y PG13 no disponible. Tres trazas completas revisadas (55 llamadas); no auditoría integral de todas las afirmaciones. L04 V$PARAMETER NAME/VALUE recuperado vía ejemplo alternativo, no leer tabla completa no equivale a inventar columnas. F07 error adicional DBID/CON_ID. B3: L04 SYSAUDIT mal interpretado como objeto en lugar de tablespace; B01 join TADDR VARCHAR2/ADDR RAW sin conversión verificada; B02 CDB/RAC caveats, pregunta incluye pista DBID; B04 unnest y SQL redundante pendientes; E03/B03 correctos en semántica central. No se ejecutó SQL. No atribuir todo a conversión PDF; distinguir fallos de modelo, retrieval y evidencia incompleta.

Artefactos por caso: prompt.txt, answer.log, result.json, session.jsonl (objeto JSON pese a extensión), usage.json, resources.jsonl, export.log, engine/command.json, basalt.json, models.json/health.json, engine.log, summary.jsonl, progress.log, config.before YAML (posibles secretos, custodiar fuera de Git). En CT251 `/root/skynet-research/batch-<STAMP>/...` export original. Guardar logs de gateway/agent, CT259 journal y journal systemd host. Evidencias usuario: pegados 20261213-200132 (gateway), 200901 (B2), 202511 (B3), 202843 (C). Preservar raw en servidor, no subir sesión privada/secrets a Git.

## 10. Índice de scripts con commits inmutables

Ejecutar solo en laboratorio autorizado y si falta reproducir; **no lanzar nada de esta lista ahora**. Los wrappers leen otros commits del repo, preservar historia completa. K17 se ejecuta en CT255 con venv, K18 en CT251 con argumentos de origen transferido y destino nuevo, K19 y K21 en host. K19 rechaza índice terminado. Para K17/K18, cifras esperadas están fijadas a biblioteca de prueba; si cambia fuente, nueva versión de manifest/criterios, no falsear asserts. Cada enlace fija código y argumentos comentados del script.

| Hito | Script | Commit |
|---|---|---|
| K11 base | benchmark/local-knowledge-k11-20261213.py | d9bb4b780dbf171bc9e15f4a04e86ec2199c0338 |
| K13H parche | benchmark/qmd-k13h-quoted-passages-20261213.py | 91d7c0179c987cfe7341017510ff05212e66123a |
| K13I replay | benchmark/qmd-k13i-k11-replay-20261213.py | 5b150fb6721dc69e5ab8cb26370055dde06f572c |
| K14A guía | benchmark/qmd-k14a-skill-guidance-20261213.py | 69863a5345fa93afcad15c3e1810fdade7c32 |
| K14B regresión | benchmark/qmd-k14b-six-case-regression-20261213.py | 0b9e7546b796bf30985e7e62f4691f215586a7d7 |
| K15B parser | benchmark/qmd-k15b-pymupdf-native-20261213.py | a611162b0c4df563ed874c4e7bfd323c463c2fbc |
| K15D markdown | benchmark/qmd-k15d-native-markdown-export-20261213.py | e210eaba1e428d9c5debc6ba46dd308ee5c87ff2 |
| K15E processors | benchmark/qmd-k15e-collection-processors-20261213.py | 5a423693d597cf70a23d23b8a1cd99566e1729e8 |
| K15F estructura | benchmark/qmd-k15f-matched-structure-20261213.py | 61e6b2c6c1d12011d3b75dff57e34e2d0bc13e3c |
| K16A comparación | benchmark/qmd-k16a-paired-hermes-20261213.py | 09af9a44f32c89fdebc65e0ea68809ed8fd42012 |
| K16B Oracle Reference | benchmark/qmd-k16b-full-reference-20261213.py | 92c106427befeb75f8eca48594e0ea92aff6ca70 |
| K16C auditoría | benchmark/qmd-k16c-reference-audit-20261213.py | cfb9903ba6f81498915f7d53e432868d96174e04 |
| K16E tabla | benchmark/qmd-k16e-native-table-audit-20261213.py | 67d5c398ba139495eda265929676afda0c1dcbad |
| K16F adaptador NO ejecutado | benchmark/qmd-k16f-oracle-reference-adapter-20261213.py | 38f0f8b385bcfaf1ab177bc08b3efbdcc70acb39 |
| K17 conversión total | benchmark/qmd-k17-library-conversion-20261213.py | 899142c914b0de00fe71fba5fcc7c8a5194cf0a1 |
| K18 index | benchmark/qmd-k18-full-library-index-20261213.py | 14a5d7755ea6c6013debf138050faa6f391fb2af |
| K19 embed | benchmark/qmd-k19-full-library-embedding-20261213.sh | 9d15ca8cd675dd553e3f2c89021fcc7bca19c92d |
| K20A retrieval | benchmark/qmd-k20a-full-library-retrieval-20261213.py | 271990a4a4b730d4fd444b7fac42b754b08b4266 |
| K21A QMD | benchmark/qmd-k21a-full-library-hermes-20261213.py | 68ea0ca2123bc37678def2c52beebc4377892b29 |
| K21B fallo | benchmark/qmd-k21b-native-followups-20261213.py | 0f10cf3848a139ceb3409ba25855b4cd03e3aa2a |
| K21B1 fallo | benchmark/qmd-k21b1-stable-mcp-resume-20261213.py | 8b79859d14aa551d968e340a838c0e0de85e15c9 |
| K21B2 readiness | benchmark/qmd-k21b2-gateway-ready-resume-20261213.py | 8ea25abd90d67aa465aa80c3184e2f9d0a9babde |
| K21B3 followups | benchmark/qmd-k21b3-complex-followups-20261213.py | ea1ea145048405a3bf85d1890743cdf9711548db |
| K21C web | benchmark/qmd-k21c-native-web-ha-20261213.py | cb88efa66334fd2c922e44e63a3b9597732d8c37 |
| K22 decisión | benchmark/QMD-K17-K21-CHECKPOINT-20261213.md | 5aab900e7aed0a7d0658340e27b55ab853b172ea |

Patrón de ejecución comprobado desde prxsky1 (ejemplo B3 ya ejecutado; NO repetir por defecto):
```bash
(
set -Eeuo pipefail
pct exec 255 -- git -C /opt/skynet-repo fetch origin main
pct exec 255 -- git -C /opt/skynet-repo show \
    ea1ea145048405a3bf85d1890743cdf9711548db:benchmark/qmd-k21b3-complex-followups-20261213.py \
    > /root/skynet-k21b3.py
python3 -m py_compile /root/skynet-k21b3.py
systemd-run --unit=skynet-k21b3 --description="Skynet K21-B3" /usr/bin/python3 -u /root/skynet-k21b3.py
)
journalctl -u skynet-k21b3 -f -l
```

## 11. No volver a recorrer el camino descartado

[Arqueo de conocimiento local](LOCAL-KNOWLEDGE-RESET-20261213.md), [ROADMAP histórico](../ROADMAP.md). Open WebUI corte por página, RAGFlow General/DeepDOC512 sin parent-child no recuperó definición y tabla (solo esa configuración probada, no rechazo universal), Haystack/OpenSearch exacto sí recuperó evidencia pero bloques grandes, RRF equiparó ruido y literal, spillover al agente, filtrados/rerankers no garantizan conservar tablas/acciones y numerosas reglas propias. Conservar sus datos y experimentos, no promover nuevos wrappers. 12.000 evaluaciones, BM25 técnico, unión/ventanas, GTE/BGE/MiniLM/Pyversity, highlight, extracción de pasajes y AR01–AR32 ya documentados. No repetir por intuición. QMD no fue solución mágica: recuperación exacta, estructura, lectura nativa bajo demanda, arreglo de snippets, guía de navegación y gateway listo son las piezas que juntas han permitido avanzar. PDF imperfecto queda revisión independiente.

## 12. Plan de recuperación y siguiente paso EXACTO

1. **Inventario y backup antes de limpieza**: capturar estado real de host/CT, versiones/commit y dependencias, units y mounts, hashes de pack/drafter/expert profile/binarios, config activa Hermes/QMD/Forage y backend efectivo, repositorio íntegro, manifiestos y originales PDF, índice SQLite consistente, logs/resultados/scripts locales y configuraciones protegidas. Separar datos secretos (env, tokens, sesiones, claves) de documentación saneada. Verificar backup con restore a destino aislado, no solo tar creado. No copiar 192GB RAM ni duplicar todos los modelos descartados por defecto; dimensionar almacenamiento y clasificar antes. **Esta documentación no es un backup físico; no hay acceso SSH directo desde el chat. No se ha ejecutado inventario nuevo ni borrado nada al redactarla.**
2. Diseñar CT/VM de nueva instalación, puertos y permisos mínimos, reproducir B15-D con pack existente, Hermes exacto y QMD estable, TEI CPU/GPU por fases, Forage y browser según aislamiento; preservar antiguo hasta aceptación. No elegir UI definitiva aún ni reescribir agentes. No publicar puertos de laboratorio, separar chatbot lectura de agente de ejecución autorizada.
3. Smoke limpio de /health, modelo/contexto, backend web con journal, colección/embeddings, MCP desde gateway, sesión tras restart. Probar local-only/web-only/mixto sin forzar herramientas en perfil final, contradicción de fuentes y privacidad (no enviar evidencia privada/logs a web). No asumir que K21 demuestra enrutado autónomo mixto.
4. Calidad documental offline: reparar headings, tablas y continuidad multipágina con evidencia PDF original, adaptador específico si hace falta; no tocar índice anterior. Nuevo manifest/versionado, checks de cobertura, hashes, columnas, valores y versión; reconstruir nuevo índice/embeddings si cambian cuerpos. 44 PDF a revisar, no asumir que todos fallan igual.
5. Regresión final (propuesta 60 casos, 10 por tipo: identificador exacto, concepto, tablas, diagnóstico, versiones, seguimiento/abstención). Objetivo cero críticos, SQL inventado0, cita sin soporte0, sustituciones versión0, exactos correctos100% del conjunto convertido válido, exactitud técnica>=95%, sin agotamiento de turnos. Validar SQL real solo en laboratorio versionado; revisar fuentes y efectos, no ejecutar en producción. Medir tiempos, herramientas, recursos, continuidad y utilidad, no exigir respuestas kilométricas. Ajustar criterios explícitamente si cambian requisitos; no prometer garantía universal.
6. Solo tras aceptación, migración gradual y plan de rollback. Retirar experimentos únicamente con confirmación y backup restaurable. La arquitectura seleccionada es referencia; nuevas tecnologías quedan radar/backlog, no abrir otra fase de selección.

## Referencias maestras
- [Checkpoint modelo](../benchmark/SELECTION-CHECKPOINT-20261213.md) — B15-D, alternativas, historial de pruebas y Swift backlog.
- [Checkpoint K17–K22](../benchmark/QMD-K17-K21-CHECKPOINT-20261213.md) — evidencia por caso, fallos y decisión.
- [Web](WEB-RESEARCH-ARCHITECTURE-20261213.md) — W09-E local confirmado, instalación Forage y SDK, troubleshooting.
- [Arqueo local](LOCAL-KNOWLEDGE-RESET-20261213.md) — alternativas históricas y errores a no repetir.
- [ROADMAP](../ROADMAP.md) y [CURRENT_STATE](../CURRENT_STATE.md) — continuidad operativa.

## 13. K22 follow-through — close remaining integration risks before rebuilding

User explicitly requests completing the outstanding loose ends. Do not equate selected architecture with acceptance. K21-C1: inspect existing research gateway/agent logs and CT259 forage.service journal for 2026-12-13 20:27:45–20:28:40 UTC, correlate HA URL/query; no model reload or repeated HA request. Actual backend still unverified in historical K21-C. K21-D runner [benchmark/qmd-k21d-native-mixed-routing-20261213.py](../benchmark/qmd-k21d-native-mixed-routing-20261213.py), immutable commit 74692aefe690b4055a5c7f604947f48b76eb1784, derived from verified B2 wrapper and K11. All four fresh cases get identical native toolset web,qmdpilot (seven QMD tools plus web_search/web_extract); source selection general policy, no per-case forced tool, no terminal/write. D01 Oracle19c ORA01078 local; D02 current stable Proxmox VE web; D03 PG18.7 isolation and current maintenance release mixed; D04 arithmetic no tools. Explicit Forage Firecrawl backend, no cache/keyless fallback/rescue, retain profile credentials without printing or changing; read-only health and service guard; gateway reconciliation readiness; same B15-D, patch hash and index, no reindex. Per-case Forage journal evidence and route classification, candidate screen only, human review for useful evidence and leakage. Native comma-separated toolset filter confirmed in Hermes commit 2e0157dd9307 hermes_cli/mcp_startup.py, web tools defined in tools/toolsets.py. Runner not yet executed or compiled on host; user launch includes py_compile, generated source compile and exact anchors. Existing service must already be running, no automatic start or install. Original profile restored and temp patch cleanup verified by wrapper.

QMD upstream PR #1147 rechecked on GitHub (2026-12-13): open, merged=false, title fix(search): prefer passages that match quoted phrases. No official fix established; do not upgrade or patch installed package now. For stable packaging before rebuild: review upstream candidate vs K13-H, pin exact upstream base and reproducible minimal patch, verify original/candidate hashes, node --check and existing 83/83 suite in isolated copy, then test same full-library read-only cases. If official release later includes equivalent fix, compare rather than automatically replace. No reembedding solely for snippet change unless evidence of index-format change.

Document fidelity and technical acceptance remain separate: first audit K17 review manifests and prioritize genuine lost content, malformed headings/merged rows, version/page identity; use K16-E extraction from original PDF and K16-F candidate (not executed) only when appropriate, preserve immutable originals and versioned new output. Run exact identifier/column/table tests and new index integrity before evaluating answer correctness; include known SQL errors in B3 and source contradiction, no SQL execution outside isolated lab. No mass new experiments or destructive changes. After K21-D evidence review decide whether a targeted fix is required; then inventory/backup and clean parallel deployment as planned. No results claimed for K21-D yet.


### K21-C1 — proveedor efectivo acreditado (13/12/2026)

Logs del gateway/agente aportados por el usuario para K21-C, ventana 20:27:59–20:28:09 UTC: las tres llamadas `web_search` y las dos `web_extract` registran explícitamente `via exa` y `Exa keyless search/extract` (0.53/0.57/0.36 s de búsqueda, 0.31/0.61 s de extracción). Journal CT259 de 20:27:45 a 20:28:40 UTC: `-- No entries --`. Por tanto K21-C acredita investigación autónoma con las herramientas web nativas de Hermes usando Exa Keyless, NO Forage. No confundir con MCP exa-direct ni con fallback de inferencia. W09-E sigue siendo evidencia independiente de búsqueda local Forage mediante Firecrawl. No repetir K21-C. K21-D (74692aefe690b4055a5c7f604947f48b76eb1784) está preparado para probar web/QMD/ambas/ninguna con Forage explícito, sin fallback/rescate keyless, y correlación HTTP en CT259; pendiente de resultado. La selección de proveedor y el enrutado espontáneo en un perfil conjunto siguen siendo controles distintos. No se han cambiado servicios, modelo ni índice al registrar esta evidencia.


### K21-D — enrutado conjunto nativo, Forage y QMD (13/12/2026 21:44 CET)

Runner 74692aefe690b4055a5c7f604947f48b76eb1784, host /root/skynet-research-batch/20261213T203857Z. Gateway listo 20:40:02.656 UTC tras reconciliar qmdpilot; B15-D carga24.759s, contexto65536. Mismo índice completo 118805/126507. Las nueve herramientas (7 QMD + web_search/web_extract) disponibles en las cuatro sesiones, sin fallback de inferencia, sin errores de tools ni compresión auxiliar. Cuatro COMPLETE naturales, screen_candidate=true y route_choice_match=true, RC0, perfil original restaurado y QMD original SHA intacto, copia temporal eliminada.

| Caso | Ruta esperada/observada | wall_s | API | tools | HTTP CT259 |
|---|---|---:|---:|---:|---:|
| D01-LOCAL | local/local | 23.284 | 3 | 3 | 0 |
| D02-WEB | web/web | 61.322 | 4 | 4 | 5 |
| D03-MIXED | mixed/mixed | 116.231 | 3 | 7 | 4 |
| D04-NO-TOOLS | none/none | 7.625 | 1 | 0 | 0 |

Total 208.462s wall de turnos, 11 API,14 tools (7 QMD + 7 web). Forage journal confirma cinco POST /v2/search y cuatro POST /v2/scrape HTTP200 desde CT251 durante D02/D03 (una llamada extract agrupa dos URLs); ninguna durante D01/D04. Config explícita Firecrawl y keyless fallback/rescue/cache desactivados. D01 encuentra #bc8407 vía lex entrecomillado y vec, get real en PDF 19c p índice2150, causa/acción correctas. D02 investiga Proxmox en fuentes oficiales y extrae comunicado/foro, conclusión de versión y fecha apoyada por previews; no se ha contrastado íntegramente cada novedad, respuesta omite enlaces explícitos completos. D03 lanza dos búsquedas QMD y dos web en la misma ronda, lee secciones locales 13.2.1 (PDF índices552–553) y 13.2.2 (554–555), consulta release 18.7 y archivo de releases web; distingue fuentes y versión, explicación principal correcta, afirmación secundaria sobre PG19 no verificada en preview, falta revisión íntegra de citas, matices de snapshot/rollback. D04=391, cero herramientas. PASS de las cuatro decisiones de ruta bajo política general de fuentes y allowlist conjunta, no garantía universal ni certificación técnica. No se repite K21-C ni selección de buscador. Fuente: log de usuario Pasted text(20261213-204536).txt; conservar trazas originales completas en host y journals.

K21-D cierra el control pendiente de coexistencia/autoselección local/web/mixto/ninguna y confirma Forage en consultas completas junto a QMD. K21-C histórico permanece Exa Keyless; Forage es backend de referencia, no afirmar que quedó configurado permanentemente. Próximo: K22-A conservar empaquetado reproducible del parche QMD K13H y verificar upstream antes de reconstruir; inventario/backup de componentes y capacidades previas. Preservar skill correo-guardia, Vault/credenciales y flujos ServiceNow/Windows MCP/Thunderbird fuera de Git si contienen secretos. La existencia física de la skill y su copia aún no consta en el log K21-D; comprobar lectura y backup antes de limpieza, regresión funcional sin envío real salvo autorización. No reinstalar, borrar ni reindexar ahora.


### Inventario de capacidades preexistentes — correo-guardia (13/12/2026)

Usuario confirma mediante `pct exec 251 -- ls -lah` que existen ambas carpetas: `/root/.hermes/skills/email/correo-guardia/` (SKILL.md 11K, 17 nov 19:14; SKILL.md.bak 7.2K, 07:39; SKILL.md.bak.1794900360 y SKILL.md.bak2 6.0K, 07:16) y `/root/.hermes/skills_backup/correo-guardia-respaldo/` (SKILL.md 8.3K, 17 nov 07:46; SKILL.md.bak 4.5K, 00:23). Existencia confirmada; integridad por hash, estado curator pin, dependencias, credenciales y ejecución funcional aún no comprobados. La copia de respaldo es anterior a la activa: preservar AMBAS carpetas completas y no sobrescribir la activa con la antigua. Incorporar al inventario/backup protegido de CT251, junto con configuración, Vault y conexiones necesarias; no subir contenido privado ni secretos a Git. Regresión obligatoria de esta capacidad antes de retirar instalación anterior, sin envío real de correo ni cambios en sistemas externos durante la prueba salvo autorización explícita. No se modificó ningún archivo de la skill ni se realizó backup físico en esta comprobación.


### Regresión real Hermes Desktop + B15-D + correo-guardia (13/12/2026, 22:09–22:11 CET)

Usuario añadió endpoint independiente `basalt-b15d` al perfil habitual Hermes desde Desktop Settings > Providers > Custom Endpoints > New endpoint, URL http://192.168.0.164:8134/v1, Chat Completions, modelo `Qwen4-35B-A3B UD-Q4_K_XL MTP vision`, contexto65536, sin clave, discover models activo. Arranque CT250 unit transitoria skynet-b15d-correo-test desde basalt.json de K21-D; health loaded=true y logs DFlash2/spec8/KV int8/context65536. El nombre del host llama-cpp es histórico; proceso basalt. Test del formulario produjo max_tokens=1 aparente, no fallo de carga. Primer intento en sesión antigua seleccionó Qwen Compression 4B (192.168.0.167:8081), APIConnectionError y autorecovery, no alcanzó Basalt. Chat nuevo con B15-D: aritmética correcta en 5.393s (execute_code por instrucciones del perfil habitual, no comparar con política no-tools del benchmark), tortilla 3.337s sin tools. La exportación Desktop no contiene metadata del modelo (session=null); atribución B15-D por selección visible y procedimiento del usuario, no auditoría independiente del journal de esta última sesión.

Prueba real skill correo-guardia: 90.210s desde mensaje usuario a respuesta final, 4932 reasoning tokens, 13 llamadas/resultados (9 browser_exec, 1 skill_view, 1 tool_describe, 1 tool_call/browser_vault, 1 execute_code), 18.537s entre mensajes tool call y resultado; restante71.673s incluye inferencia, ejecución/gestión no contabilizada y otros overheads, no exclusivamente GPU. Usuario confirma resultado correcto y sensiblemente más rápido. Referencia anterior GPT-OSS 262s de otra incidencia: reducción observada65.6%, factor2.90, no benchmark controlado. Skill_view cargó versión activa 1.0.0, Vault local fill 2 campos identifier_filled=true; comprobó presencia de contraseña mediante booleano sin leer su valor, login correcto, búsqueda filtrada, título de registro verificado, extracción de datos y enlace mailto generado con urllib.parse.quote, entrega para revisión humana. No envío de correo observado. El usuario confirma corrección; entorno producción inferido por agente y explicitado, no confirmado como campo de ServiceNow. Fuente: exportación privada Desktop aportada por usuario, no subirla ni identificadores, credenciales, URLs corporativas, nombres, datos de incidencia ni correo a Git.

Optimización posterior: la skill tiene contradicción en Vault (afirma que solo rellena contraseña y que solo guarda usuario); nuevo Vault efectivamente rellenó ambos campos. Los mapeos antiguos indican Resuelto=3, impacto/urgencia máximos=104, pero DOM de esta incidencia mostró select state=6 Resuelto, impact=101 Extenso/Generalizado, urgency=101 Crítica. Agente hizo tres llamadas adicionales tras extracción inicial (regex body no fiable, inspección de texto, lectura de select.selectedIndex), finalmente obtuvo etiquetas reales. Recomendación: priorizar opciones seleccionadas del DOM, no hardcodear mapeos de un solo registro; extraer campos de whitelist y etiquetas juntas, corregir nota Vault y mantener verificación booleana, sin relajar validaciones de identidad ni autorización. No tocar skill durante selección de arquitectura; incluir mejora en regresión tras backup. PASS funcional de skill con nuevo motor según usuario; falta regresión abierta/resuelta, verificación click Thunderbird si no se ha hecho y comparación controlada. No modificar servicios ni skill al registrar.
