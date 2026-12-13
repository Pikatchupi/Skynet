# Skynet — Investigación web: arquitectura elegida y guía operativa

Fecha: 2026-12-13, checkpoint tras W08-D y antes del resultado de W09.
Estado: **selección funcional provisional, integración nativa local validada sin modelo; aceptación end-to-end W09 pendiente**. Este documento complementa [ROADMAP.md](../ROADMAP.md) y [selección de modelos](../benchmark/SELECTION-CHECKPOINT-20261213.md). Sustituye las propuestas históricas de buscador como arquitectura de referencia; no elimina sus resultados.

## 1. Decisión y motivación

Mantener Hermes Agent como orquestador nativo. Qwen4 35B A3B B15-D con Basalt-Ada DFlash2 es el perfil de referencia congelado. Forage local resuelve búsqueda y extracción HTTP; el navegador Chromium nativo de Hermes permite investigar la estructura de páginas, seleccionar secciones, tablas y enlaces. El modelo decide qué herramientas necesita, no un pipeline nuevo de investigación. No desarrollar conectores, parsers ni un agente propio por defecto.

Flujo lógico:
1. Hermes / Qwen4 formula búsquedas de documentación pública, preferentemente fuentes primarias y versión exacta.
2. web_search → proveedor nativo firecrawl → SDK Firecrawl → HTTP autenticado al Forage local CT259:3672 → motores de búsqueda públicos → títulos, URLs, descripciones.
3. web_extract → mismo proveedor → /v2/scrape, extracción de documento (útil para páginas cortas); o browser_exec → Chromium local CT251 por CDP → sitio original, inspección DOM y extracción dirigida (útil para documentos largos, tablas, navegación).
4. Hermes contrasta evidencias y redacta respuesta con referencias, reconoce ausencias y discrepancias. Verificar código generado aparte: recuperar el texto correcto no certifica SQL ni comandos.

Las ramas 2 y 3 son herramientas disponibles, no pasos obligatorios de todas las consultas. No confundir navegador local con un buscador: W07 demuestra navegación/selección; W07-B demuestra el coste de intentar usar buscadores directamente desde navegador automatizado. Forage reduce ese coste mediante su gestión especializada de motores. No garantiza acceso a todos los buscadores ni ausencia de CAPTCHAs. Independencia de API comercial de intermediación, **no independencia de motores de búsqueda públicos ni de sitios de origen**.

Siguiente fase: Haystack/OpenSearch como herramienta local de conocimiento, conservar BGE-M3, reranker e índices; aún no forma parte de la integración web validada. Posteriormente investigación combinada, permisos, interfaces, aceptación real y memoria.

## 2. Inventario reproducible

| Componente | Referencia validada |
|---|---|
| Host | prxsky1, Proxmox, Ryzen 9 7900, 192 GB RAM, RTX 4060 Ti 16 GB |
| CT250 | 192.168.0.164, inferencia Basalt-Ada 0.7.2, B15-D, contexto 65536, reasoning low |
| CT251 | 192.168.0.165, Hermes Agent v1.0.0, Git 2e0157dd9307, /root/.hermes/hermes-agent, launcher /root/.local/bin/hermes |
| CT259 | 192.168.0.173:3672, Forage 1.4.2, Debian 13, LXC no privilegiado, 4 vCPU, 4 GiB RAM, 1 GiB swap, 16 GiB disco, onboot=0 |
| CT255 | 192.168.0.170, Haystack/OpenSearch, repositorio /opt/skynet-repo; integración pendiente |
| CT102 | SearXNG existente; no forma parte de la combinación elegida |

B15-D: pack `/mnt/modelos/basalt/dflash2-experiments/basalt-final-20261212T104324Z/Qwen4-35B-A3B-UD-Q4_K_XL-v3-DFlash2.basalt`. ID servido `Qwen4-35B-A3B UD-Q4_K_XL MTP vision` (etiqueta, no confundir con drafter real DFlash2). Motor, configuración íntegra y reservas SW02/SW03/S11 en checkpoint de modelos enlazado arriba. No cambiar parámetros de inferencia al diagnosticar búsqueda.

### Forage

Instalación nativa sin Docker, servicio `forage.service`, usuario forage, código /opt/forage, Python /opt/forage/venv/bin/python (3.13), /etc/forage/config.yaml, /etc/forage/forage.env (root-only, FORAGE_API_KEYS; **no copiar valor al repositorio ni a logs**). Xvfb :99, Playwright, Chromium del pool. Escucha 0.0.0.0:3672 en LAN, autenticación activa, no publicar Internet. Instaladores originales en host /root/skynet-install-forage.sh y /root/skynet-install-forage-resume.sh (segundo tras reparar índices APT con 404). No se han versionado esos scripts completos en este checkpoint: respaldarlos antes de reconstruir.

Configuración registrada en W06 (resumen de parámetros, no sustituto del YAML instalado):
- server: host 0.0.0.0, port 3672, workers 1, max_inflight 8.
- search: provider forage, engines [yahoo, google, bing, duckduckgo], default_lang en-US, resolve_urls true.
- search browser: local/playwright, headless false bajo Xvfb, retries 0.
- extract: max_content_chars 250000, timeout 60, respect_robots true, allow_private_targets false.
- browser: engine playwright, min_idle 1, max_instances 2, headless true (pool de extracción), stealth false, fallback_solver false, search_engine_overrides {}.
- auth.enabled true; metrics.enabled false.

API: /health (sin auth), POST /search y /extract (nativas), POST /v2/search y /v2/scrape (compatibles Firecrawl, verificadas), también /v1 y API SearXNG (montadas, no elegidas). Algunos parámetros opcionales de Firecrawl son ignorados por Forage: origin; en scrape blockAds, fastMode, maxAge, mobile, removeBase64Images, skipTlsVerification, storeInCache. No asumir equivalencia completa de API. Confirmar configuración real antes de restaurar; no desactivar autenticación o seguridad para solucionar conectividad.

### Hermes y dependencia crítica

```bash
pct exec 251 -- /root/.local/bin/hermes pm install --extra firecrawl
pct exec 251 -- /root/.local/bin/hermes pm status
```

Instalación oficial realizada 10:27:40–10:27:48 UTC, sin advertencias, firecrawl-py==4.53.2 (pin del pyproject.toml del commit instalado). No instalar con pip a mano ni habilitar security.allow_lazy_installs. El gestor puede sustituir el entorno completo; no reutilizar un Python antiguo.

- Antes: /root/.hermes/installs/8a4017c4cabfe15f/environments/543d44998fd842848a0b20d07482a7b6/venv/bin/python3.14 (sin SDK).
- Después: /root/.hermes/installs/8a4017c4cabfe15f/environments/eb6de8d117064886b83d4e0383aee102/venv/bin/python3.14 (SDK 4.53.2; válido a fecha del checkpoint). Los hashes de ruta pueden cambiar tras futuras instalaciones.
- Lanzar el agente por /root/.local/bin/hermes, no por una ruta de Python congelada.

Perfil de investigación /root/.hermes/profiles/research/config.yaml. Los runners guardan y restauran config original; estos valores describen la **configuración de prueba elegida, no afirman que el perfil permanente ya esté cambiado**:

```yaml
web:
  backend: firecrawl
  search_backend: firecrawl
  extract_backend: firecrawl
  keyless_fallback: false
  keyless_rescue: false
  cache_enabled: false # durante aceptación, para demostrar ruta; producción por decidir
tools:
  tool_search:
    enabled: "off"
agent:
  max_turns: 12
  budget_warning_ratio: 0.75
  run_budget_seconds: 900
  api_max_retries: 1
  auto_recovery_cycles: 0
browser:
  cloud_provider: local
  use_real_profile: false
  executable_path: /root/.hermes/tools/chromium-1254/chrome-linux64/chrome
```

Valores browser del runner; validar claves efectivas contra config_defaults.py al actualizar. W07 confirmó ejecución local. Chromium 1208 y 1254 ya instalados, cdp-use 1.4.5 y browser-harness 0.1.13. No instalar otro navegador. Toolsets de laboratorio `-t web,browser,terminal`; browser_exec requiere soporte terminal en esta versión. Terminal directo no usado en W07/W08; la instrucción del prompt no es aislamiento real. Perfil sin sesión personal ni credenciales de sitios. Timeout exterior 1200 s. Puerto W09 8132. Endpoint de Forage en variables FIRECRAWL_API_URL=http://192.168.0.173:3672, FIRECRAWL_API_KEY desde FORAGE_API_KEYS. Inyectar al proceso sin escribir clave en argumentos visibles, historial, Git ni archivos de resultados. El runner W08/W09 transfiere temporalmente env root-only a /run de CT251 y borra al salir.

## 3. Camino recorrido, no repetir por defecto

| Prueba | Resultado | Decisión |
|---|---|---|
| W01/W02 Exa nativo | extract largo truncado; límite Hermes 15k, upstream también limita; pérdida de secciones | Referencia externa, no base definitiva |
| W02-B/W03/W04 Exa MCP directo | ~40k bytes por respuesta, offset; G01 296.232 s, spillover, offsets aproximados, guard de tools fallido (puentes dinámicos), respuesta parcial | No aumentar contexto o límites a ciegas; no repetir W04 |
| W05/W05-B DDGS 9.16.0 | Brave URLs relativas /go/v1/, Yahoo 5/5 absolutas, otros sin resultados en probe G01; nativo no expone engine | Aparcado sin parche |
| SearXNG/OpenSERP | Evaluados previamente con limitaciones de calidad/fiabilidad; proveedor SearXNG nativo no añade Bearer necesario para Forage | No repetir ni quitar auth |
| W06 Forage directo | 3/3 búsquedas, 15/15 URLs absolutas, Yahoo; PG extracción 99.863 chars con anclas relevantes; Oracle/ZFS relevancia mejorable | Servicio candidato; validación integración posterior |
| W07 G01 browser | 100.783 s, 10 browser_exec, 11 API; DOM 6.358 chars de sección vs 97.746 capítulo (-93.5%); 3.450 reasoning tokens | PASS recuperación dirigida; PARTIAL respuesta SQL. No demostró búsqueda desde cero |
| W07-B G03 browser | 252.924 s, 12/12 iteraciones, INCOMPLETE; CAPTCHA/403/irrelevancia, escasa evidencia | No aumentar presupuesto sin revisar trazas |
| W08 G03 web + browser | 159.620 s, 3 búsquedas y 9 browser_exec, manuales v2.2, respuesta parcial menor | PASS investigación híbrida, NO acredita ruta Forage |
| W08-A/B | Firecrawl seleccionado y URL/clave reconocidas; API local directa 200; herramienta nativa falla por SDK ausente | Instalar extra oficial |
| W08-C | pm install --extra firecrawl, 4.53.2, nuevo venv | PASS |
| W08-D | web_search 5 resultados (2 primeras Oracle 19c oficial), web_extract manual zpool-status 4353 chars whole; POST /v2/search y /v2/scrape 200 en CT259 10:28:53/54 UTC | PASS integración nativa local sin modelo |
| W09 G02 | Runner preparado; resultado no recibido al redactar | Pendiente aceptación end-to-end |

W08 original: Hermes registró firecrawl y devolvió resultados, pero CT259 no recibió peticiones. Relojes coincidentes. Origen efectivo aún no identificado (no afirmar que fue Exa, caché ni cloud sin evidencia). route_ok y fallback_active=false validan ruta de **inferencia** y conjunto de herramientas, no ruta web. W08-D sí acredita local mediante journal. Google CAPTCHA registrado también en W08-D; resultado global correcto, motor concreto no identificado. El proveedor registró 10 resultados y devolvió 5 al solicitante; no confundir ambos límites.

Referencia Exa original B15-D G01/G02/G03: 152.522/97.541/97.264 s. W07 vs Exa original G01 -33.9% tiempo; W08 vs W07-B G03 -36.9%, pero W07-B no completó. No extrapolar a todas las tareas ni comparar como si fueran idénticas las rutas/prompt. Calidad SQL no certificada, W07 redondeo double precision e incorrecto reset; W08 eventos limitados en RAM omitidos, interpretación de errores permanentes y redundancia requiere matices.

## 4. Diagnóstico operativo (en orden)

No reiniciar, reindexar, cambiar modelo ni instalar otro buscador hasta identificar la capa fallida. Ejecutar desde prxsky1. Mantener `set -e` solo en subshell/script, no en shell SSH interactiva.

### A. Estado y reloj

```bash
pct status 259
pct exec 259 -- systemctl status forage.service --no-pager
pct exec 259 -- journalctl -u forage.service -n 60 --no-pager -o short-iso
pct exec 251 -- curl -fsS --max-time 10 http://192.168.0.173:3672/health
pct exec 259 -- date -u
date -u
```

Si health falla: CT parado (onboot=0), servicio, escucha, red/firewall, no tocar modelo. Si health funciona, no implica autenticación ni búsqueda válidas.

### B. Probar HTTP y herramientas nativas sin inferencia

Repetir W08-D de manera aislada: mismo SDK, HERMES_HOME temporal, configuración web explícita, sin caché/rescate. El bloque siguiente no modifica el perfil research, no imprime la clave y conserva error de ejecución. Si el intérprete antiguo deja de existir, obtener la ruta actual a partir del gestor/entornos y verificar el SDK, no instalar paquetes a ciegas.

```bash
(
set -Eeuo pipefail
trap 'pct exec 251 -- rm -f /run/skynet-web-probe.env' EXIT
pct exec 259 -- grep '^FORAGE_API_KEYS=' /etc/forage/forage.env |
    pct exec 251 -- bash -c 'umask 077; cat > /run/skynet-web-probe.env'
pct exec 251 -- bash -s <<'SH'
set -Eeuo pipefail
TMP=$(mktemp -d /run/skynet-web-probe.XXXXXX)
trap 'rm -rf "$TMP"' EXIT
. /run/skynet-web-probe.env
export FIRECRAWL_API_KEY="$FORAGE_API_KEYS"
export FIRECRAWL_API_URL=http://192.168.0.173:3672
export HERMES_HOME="$TMP"
PY=/root/.hermes/installs/8a4017c4cabfe15f/environments/eb6de8d117064886b83d4e0383aee102/venv/bin/python3.14
cd /root/.hermes/hermes-agent
cat > "$TMP/config.yaml" <<'YAML'
web:
  backend: firecrawl
  search_backend: firecrawl
  extract_backend: firecrawl
  keyless_fallback: false
  keyless_rescue: false
  cache_enabled: false
YAML
timeout 180 "$PY" -u - <<'PY'
import os, json, asyncio, logging, importlib.metadata
import httpx
logging.basicConfig(level=logging.INFO)
q = 'Oracle 19c Data Guard V$DATAGUARD_STATS DATUM_TIME'
r = httpx.post(os.environ['FIRECRAWL_API_URL'] + '/v2/search',
    headers={'Authorization': 'Bearer ' + os.environ['FIRECRAWL_API_KEY']},
    json={'query': q, 'limit': 5}, timeout=60, trust_env=False)
print('HTTP DIRECT:', r.status_code)
r.raise_for_status()
assert r.json().get('success')
from tools import web_tools as wt
from plugins.web.firecrawl import provider as fc
print('SDK:', importlib.metadata.version('firecrawl-py'))
mode, cfg, _ = fc._get_direct_firecrawl_config()
assert mode == 'sdk' and cfg.get('api_url') == os.environ['FIRECRAWL_API_URL']
assert not fc._use_keyless_ring('search') and not fc._use_keyless_ring('extract')
assert wt._get_search_backend() == 'firecrawl'
s = json.loads(wt.web_search_tool(q, limit=5))
hits = s.get('data', {}).get('web', [])
print('SEARCH:', s.get('success'), len(hits))
for h in hits:
    print(h.get('title'), h.get('url'))
assert s.get('success') and hits, 'Native search failed or empty'
url = 'https://openzfs.github.io/openzfs-docs/man/v2.2/8/zpool-status.8.html'
raw = asyncio.run(wt.web_extract_tool([url], format='markdown', char_limit=12000))
items = json.loads(raw).get('results', [])
print('EXTRACT:', [(i.get('url'), len(i.get('content') or ''), i.get('error')) for i in items])
assert items and items[0].get('content') and not items[0].get('error')
PY
SH
)
pct exec 259 -- journalctl -u forage.service -n 35 --no-pager -o short-iso
```

Este bloque combina las pruebas anteriores con asserts; **no se ha ejecutado literalmente como conjunto** al documentarlo, aunque las llamadas individuales y las formas de respuesta están comprobadas en W08-B/D. Esperar tres POST en journal si todos los pasos se ejecutan sin caché (dos search, uno scrape); contrastar por hora/origen. No considerar exitoso si no hay entradas correspondientes.

### C. Si HTTP directo OK y herramienta falla

- `not installed and lazy installs are disabled: ['firecrawl']`: comprobar Python real y versión. pm install --extra firecrawl únicamente si falta, comprobar nuevo venv. No activar lazy installs.
- `401/403` del API local: clave/env/auth, comprobar sin divulgar secretos; distinguir de un 403 del sitio de origen.
- `Web search via ...` distinto de firecrawl: configuración efectiva del perfil, plugins, variables, precedencia y fallback. Revisar código exacto de versión antes de modificar.
- `firecrawl` con resultados pero journal local vacío: comprobar caché de búsqueda, variables del proceso real, perfil, modo de cliente, URL; no aprobar ruta hasta verificar el servidor. No confundir log del nombre del plugin con el endpoint.
- API compatible devuelve error por parámetro no soportado: inspeccionar respuesta HTTP y schema de la versión; las opciones ignoradas conocidas no impidieron W08-D.
- CAPTCHA/403 en buscador: revisar logs de Forage, motores, resultados absolutos/relevancia; no prometer acceso ni intentar eludir desafíos. Evaluar disponibilidad normal y fuentes alternativas permitidas.
- Extracción muy larga: mirar char_limit, logs de whole/truncated y evidencia real; seleccionar sección DOM con browser_exec cuando proceda. No asumir que whole acredita completitud de la página original.
- `max_iterations_reached(12/12)`: revisar todas las llamadas; distinguir búsqueda atascada de investigación productiva. Ajustar presupuesto solo con evidencia.
- Respuesta incorrecta aunque recuperación correcta: revisar fuentes, versión, interpretación y validación de SQL/comandos por separado; no cambiar el buscador por reflejo.

Logs Hermes: /root/.hermes/profiles/research/logs (buscar `Web search via`, `Firecrawl search`, `keyless rescue`, sin exportar secretos); journal CT259 y journal de unidad benchmark del host. Registrar hora UTC y rutas.

## 5. Evidencias y aceptación

| Artefacto | Ubicación |
|---|---|
| Runner original versionado | [benchmark/research-round2-20261212.py](../benchmark/research-round2-20261212.py), bd1cd27 |
| W02-B | CT251:/root/skynet-research/web-W02B-20261213-091507 |
| W04 | host /root/skynet-research-batch/20261213T091827Z y /root/skynet-web-w04-results.tar.gz |
| W06 | CT259:/root/forage-W06/ |
| W07 | host /root/skynet-research-batch/20261213T095938Z, /root/skynet-browser-w07-results.tar.gz |
| W07-B | host /root/skynet-research-batch/20261213T100657Z, /root/skynet-browser-w07b-results.tar.gz |
| W08 | host /root/skynet-research-batch/20261213T101520Z, /root/skynet-browser-w08-results.tar.gz |
| Runners locales | /root/skynet-browser-w07.py, -w07b.py, -w08.py, -w08-launch.sh, -w09.py, -w09-launch.sh (estos últimos preparados; confirmar existencia al recibir ejecución) |

No se han copiado los tarballs, instaladores ni runners derivados completos a Git desde este chat (sin acceso directo al host). Antes de limpiar o reinstalar, preservar los archivos, hashes, YAML saneado, paquetes/versiones y corpus; secretos en backup protegido separado. No exponer claves ni sesiones. Mantener las evidencias originales y fallos, no solo éxitos.

W09: mismo G02, B15-D, contexto 64K, reasoning low, 12 iteraciones, Firecrawl local con SDK, caché/rescate desactivados, web+browser+terminal de laboratorio. Aceptación: transporte completo, route_ok, journal Forage correspondiente a llamadas, URLs y versiones correctas, evidencia suficiente, comandos/SQL revisados documentalmente y separación de errores de interpretación. No dar por aprobado sin sesión/answer/journal. Si falla, diagnóstico dirigido; no repetir todo el benchmark.

## 6. Límites y decisiones futuras

- No declarar producción ni fiabilidad global a partir de una prueba de integración. Aislar navegador/terminal, permisos mínimos, egress, redes privadas y secretos antes de producción. Forage utiliza Chromium sin sandbox dentro de LXC no privilegiado; revisar aislamiento.
- Navegación autenticada y Agent Screen solo como evaluación futura en portales autorizados y conforme a contratos; no activar sesiones reales ahora.
- Consolidación final: inventario producción/reserva/laboratorio/descartado, backup restaurable, valorar reconstrucción limpia antes de retirar el anterior. Sin borrados ahora.
- Radar tecnológico separado: nueva alternativa solo si aporta valor material demostrado y compatible; conservar alternativas y motivos, no por coste hundido.
- No reabrir selección de modelos ni repetir G01/G03 sin hipótesis concreta. Tras W09, avanzar a RAG local y contraste de fuentes.

## Referencias de código y checkpoints

- Hermes commit instalado: https://github.com/NousResearch/hermes-agent/tree/2e0157dd9307
- [provider Firecrawl](https://github.com/NousResearch/hermes-agent/blob/2e0157dd9307/plugins/web/firecrawl/provider.py), [web_tools](https://github.com/NousResearch/hermes-agent/blob/2e0157dd9307/tools/web_tools.py), [registro de proveedores](https://github.com/NousResearch/hermes-agent/blob/2e0157dd9307/agent/web_search_registry.py), [rescue](https://github.com/NousResearch/hermes-agent/blob/2e0157dd9307/tools/web_tools_rescue.py), [dependencias](https://github.com/NousResearch/hermes-agent/blob/2e0157dd9307/pyproject.toml), [pm CLI](https://github.com/NousResearch/hermes-agent/blob/2e0157dd9307/pm/cli.py).
- Checkpoints Git de Skynet: 3cd0b24 (W06/W07), 024edea (consolidación), 781495f (W07), 9fd35e7 (W08 con ruta pendiente), dfcdba1 (W08-D confirmado).
- Fuentes técnicas usadas: https://www.postgresql.org/docs/18/monitoring-stats.html ; https://openzfs.github.io/openzfs-docs/man/v2.2/8/zpool-status.8.html ; https://docs.oracle.com/en/database/oracle/oracle-database/19/refrn/V-DATAGUARD_STATS.html .

## 7. W09 — resultado y discrepancia de ruta (13/12/2026)

W09 G02 B15-D: COMPLETE, 272.121 s, 11 API, 16 herramientas (7 web_search, 9 browser_exec), 175707 input acumulado, 17526 output, 11622 reasoning, cache read 152249, route_ok=true, sin fallback de inferencia. Host /root/skynet-research-batch/20261213T102956Z, export /root/skynet-browser-w09-results.tar.gz, runner /root/skynet-browser-w09.py. No terminal directo ni web_extract. 3 búsquedas vacías, 4 con resultados; corrigió URLs y esperó carga DOM, recuperó referencias 19c y guía 10.2.1.1/10.6. Respuesta PARTIAL: conclusión central correcta sobre DATUM_TIME y regla de 30s (esta regla en contexto de apply lag); SQL de solo lectura y nombres de vistas/columnas revisados documentalmente, no ejecutados. Persisten defectos: V$ARCHIVED_LOG sin REGISTRAR='RFS' ni selección de encarnación, THREAD#=1 fijo, DEST_ID=1 arbitrario, estados MRP/RFS demasiado categóricos; no tratar espera normal de redo como fallo. No certificar SQL.

**Bloqueo de aceptación de ruta:** forage-journal.log contiene '-- No entries --' otra vez, pese a SDK instalado y caché/rescate desactivados en runner. W08-D sigue acreditando herramientas nativas en proceso aislado; W09 NO demuestra Forage end-to-end. No cerrar fase ni repetir el benchmark completo. Pista de código Hermes 2e0157dd9307: hermes_cli/env_loader.py, load_hermes_dotenv y _clear_known_keys_missing_from_dotenv eliminan variables heredadas gestionadas por perfil que no están definidas en su .env, y los valores del archivo prevalecen sobre shell. Hipótesis a comprobar en perfil research con comparación de URL y clave (booleanos únicamente, sin mostrar secretos) antes/después de load_hermes_dotenv. Si se confirma, usar .env del perfil, copia de seguridad protegida y escritor oficial save_env_value; verificar ruta con llamada pequeña del agente real y journal. No cambiar global ni volver a instalar SDK. No afirmar origen exacto de resultados W08/W09 hasta verificar. Referencia: https://github.com/NousResearch/hermes-agent/blob/2e0157dd9307/hermes_cli/env_loader.py .

### W09-A: resultado de diagnóstico de entorno

La prueba directa con HERMES_HOME=research y variables heredadas conservó URL y clave tras load_hermes_dotenv. No se confirma la hipótesis de eliminación/sobrescritura en ese proceso. El bloque condicional no escribió .env; el proceso posterior, tras unset de ambas variables, falló con 'Sin configuracion directa', resultado compatible con ausencia de configuración persistente. El comportamiento del launcher/agente completo continúa sin explicar. Próximo paso: configurar las dos variables localmente en .env de research mediante save_env_value y backup protegido, verificar nuevo proceso sin variables heredadas, y smoke real con una búsqueda pública y journal CT259. No modificar perfil global ni repetir G02 completo para diagnosticar ruta.

### W09-B: configuración persistente de research verificada

PASS 2026-12-13 10:43 UTC. Guardadas FIRECRAWL_API_URL=http://192.168.0.173:3672 y FIRECRAWL_API_KEY (valor no versionado) mediante save_env_value en /root/.hermes/profiles/research/.env, modo 0600. Copia previa protegida /root/.hermes/profiles/research/.env.before-w09b-20261213-104258. Nuevo proceso sin variables heredadas: modo sdk, URL local, clave presente, keyless false; FirecrawlWebSearchProvider.search('Oracle 19c V$DATAGUARD_STATS', limit=3) success, tres URLs, dos primeras Oracle 19c oficial. CT259 journal 10:43:02 UTC POST /v2/search HTTP 200 desde 192.168.0.165. Se acredita persistencia del perfil y llamada directa, no todavía CLI completa. No repetir SDK ni G02; W09-C smoke de agente real con una búsqueda, mismo B15-D y perfil research, cache/rescate desactivados, sin inyección de variables FIRECRAWL por runner, cotejar sesión y journal. Mantener separación entre configuración persistente de credenciales y ajustes web temporales de runner. Causa exacta de discrepancia histórica W08/W09 sigue sin demostrarse.

### W09-C: smoke del agente completo aún sin acreditar ruta

2026-12-13 10:44 UTC: COMPLETE, 11.57 s inferencia, 3 API, 2 tool_calls, 15009 input, 783 output, 420 reasoning, route_ok=true; B15-D port8133. Host /root/skynet-research-batch/20261213T104350Z, runner /root/skynet-browser-w09c.py, session local-20ed7051fbbf08c5e99ab5f906cab7aca8a1e08e17c8a8f9ba9df4a94fed9d3e. Journal desde inicio del smoke: -- No entries --. No concluir que las dos llamadas fueran búsquedas ni que devolvieran resultados válidos sin leer session.jsonl/answer.log. W09-B persistencia y proveedor directo PASS, agente end-to-end aún pendiente. Próximo: inspeccionar trazas del smoke ya ejecutado, proveedor/errores/caché, journal sin ventana temporal y launcher/config efectiva, sin iniciar inferencia ni reinstalar. Eliminar hipótesis solo con evidencia; mantener configuración persistente mientras se diagnostica.

### W09-D: causa inmediata confirmada por session.jsonl y logs

Las dos llamadas web_search de W09-C devolvieron error idéntico antes de petición HTTP: `venv: not installed and lazy installs are disabled: ['firecrawl']: this process is not running from the install's dependency environment (/root/.hermes/tools/python-3.14.9+20261021-linux-x64)`. El gateway seleccionó firecrawl y falló en 0.01/0.00 s. Forage sin peticiones confirmadas, no un simple problema de journal. Qwen4 se abstuvo explícitamente de inventar resultados, aunque repitió una llamada fallida. W09-C transporte COMPLETE pero búsqueda FAIL. W08-D y W09-B usaron el venv eb6de8... con SDK, no el runtime real del gateway. Investigar proceso gateway/TUI existente, fecha de arranque, entorno y launcher, posible proceso persistente previo a rebuild; no afirmar esa causa raíz hasta verificar. No reinstalar SDK ni activar lazy installs. W08/W09 origen histórico de resultados web_search sigue sin determinar; browser_exec sí recuperó páginas originales. Siguiente: inventario de procesos y ruta de ejecución sin exponer claves, reinicio dirigido solo si se confirma gateway obsoleto; smoke después.

### W09-E — ruta local del agente confirmada tras reiniciar Gateway

2026-12-13: gateway default multiplexer PID 37277 iniciado 2026-12-11 06:33:07 UTC, anterior a instalación del extra firecrawl. Reinicio dirigido de hermes-gateway.service en CT251 a las 10:49:59 UTC, nuevo PID 113567, active; research usa ese gateway. Mismo runner W09-C, sin inyección de variables FIRECRAWL y sin otro cambio de configuración: COMPLETE, 23.023 s, 2 API, 1 tool call, 10158 input, 346 output, 67 reasoning, route_ok=true. Host /root/skynet-research-batch/20261213T105007Z, session local-8f5ce943f8fea059a792f26dd017b565b136851f8b2d49d0154d2345137e5075. CT259 journal 10:51:29 UTC confirma POST /v2/search HTTP 200 desde CT251 192.168.0.165:42724 con query Oracle 19c V$DATAGUARD_STATS DATUM_TIME. Google CAPTCHA registrado, motor efectivo no identificado. Ruta end-to-end de búsqueda PASS; falta leer answer.log para verificar resultados útiles, HTTP 200 solo no acredita contenido. W08-D acredita extracción nativa aislada, W07/W08/W09 navegador. Causa operativa del fallo W09-C confirmada por reinicio del gateway antiguo tras rebuild; no reinstalar ni habilitar lazy installs. Antes de consolidar, recordar que runner restaura ajustes web originales, por lo que backend persistente todavía requiere selección en research, además de credenciales ya guardadas. No repetir benchmark completo. Próxima fase Haystack integrado con Hermes, después pruebas combinadas y validación objetiva mediante BBDD/laboratorios aislados y versionados, sin segundo modelo salvo necesidad demostrada. No conectar producción. Modelo permanece congelado.

### W09-E — aceptación de contenido y cierre de selección web

Respuesta real answer.log recibida: cinco títulos y URLs, primera y segunda fuentes oficiales Oracle 19c (V-DATAGUARD_STATS.html y V-DATAGUARD_STATUS.html), otras LUXOUG, cnblogs y dbtut. Coincide con única petición registrada por Forage. Búsqueda extremo a extremo PASS (ruta, contenido, abstención ante error en W09-C, recuperación tras reinicio). Selección web cerrada: Forage local + SDK Firecrawl + Chromium local, sin parches ni API comercial obligatoria. Consolidación pendiente de ejecutar: backup del config.yaml de research, fijar web.backend/search_backend/extract_backend=firecrawl, web.keyless_fallback/rescue=false, web.cache_enabled=false (fase de aceptación), browser.cloud_provider=local, browser.use_real_profile=false, browser.executable_path al Chromium ya probado. Mantener secreto en .env de research modo 0600, no versionarlo. Verificar configuración efectiva y reiniciar gateway controladamente si necesario para adoptar ajustes. No cambiar inferencia, no repetir batería web. Siguiente: inventario Haystack existente y mecanismos nativos de herramientas de Hermes; preferir interfaz estándar sin nuevos orquestadores. Verificación objetiva en laboratorio después de investigación combinada.
