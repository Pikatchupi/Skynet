# Skynet — configuración de contexto para instalación limpia
2026-12-17. CTX-COMP04 / SKY-UI-CTX01. Receta de configuración sobre servicios instalados; reconstrucción integral desde cero no ejecutada. Sin parches nuevos ni cambios de backend. Arquitectura objetivo INSTALL01-D.

## Hermes (skynet-agent)
Hermes 1.0.5, commit e84079c39520; Basalt qwen4-base, contexto 131072, endpoint operativo histórico http://192.168.0.164:8134/v1/ (resolver según nueva red).
En shell de login del contenedor, respaldar config.yaml con permisos 0600 antes de editar. Ajustes nativos:
```bash
hermes config set compression.threshold_tokens 106496
hermes config set auxiliary.compression.reasoning_effort none
```
Reproducir y verificar en YAML, conservando otros ajustes:
```yaml
compression:
  threshold_tokens: 106496
  proactive_prune_tokens: 65536
auxiliary:
  compression:
    provider: main
    model: qwen4-base
    reasoning_effort: none
    extra_body:
      enable_thinking: false
    timeout: 120
```
Contexto modelo 131072; conservar ratio .20, protect_last_n 8, max_attempts 5 y demás política del checkpoint CTX128/COMP03-B, contrastando nombres exactos en versión instalada. No desactivar thinking principal. Abrir nuevo proceso CLI: los procesos antiguos pueden conservar configuración. Reiniciar gateway/dashboard solo en ventana autorizada y verificar sesiones nuevas (pendiente).
El threshold_tokens es un CAP, no el disparador directo. Código agent/context_compressor.py: _derive_trigger, _effective_threshold_percent (floor 75% para ventana <512000), _compute_threshold_tokens (considera reserva de salida), _apply_threshold_tokens_cap. Umbral observado 98304; no forzar 104 Ki ni modificar código. El porcentaje base y reserva exactos del runtime no se instrumentaron.
Evidencia 08:09:23–08:10:46 UTC, sesión real INSTALL01-D: 104652 tokens estimados → 37593, 96→28 mensajes, 42 resultados podados; aux 28178 tokens estimados, 48.413 s, total 48.671 s, committed, sin fallback/failure/overflow, intento 1/5, rearme confirmado prompt 44644 <98304. Warning reply_anchor (respuesta previa plegada, sin reinserción para alternancia estricta). INSTALL01-D dejó resultados en guía maestra; aceptación funcional acotada al CLI, no universal. No hay contador explícito reasoning del resumen. Baseline 80 Ki: 17.717/66.714/50.623 s, no comparación controlada. Rollback: restaurar backup o hermes config set compression.threshold_tokens 81920 y nuevo proceso. No aplicar candidatos de límite adicional de resumen.

## Open WebUI (skynet-chat)
Versión 0.14.0, native systemd open-webui.service, uv Python 3.12.16; origen CT257, puerto 8080, datos /opt/open-webui-data. Instalar según ficha de migración, no copiar venv. Configuración persistida por API, no editar SQL ni confiar únicamente en .env.
Provisionar usuario admin y API Keys en Authentication, generar clave desde perfil. Guardar solo localmente, nunca GitHub/logs:
```bash
install -d -m 700 /root/.config/skynet
umask 077
read -rsp "Token API Open WebUI: " OWUI_TOKEN; echo
printf '%s' "$OWUI_TOKEN" > /root/.config/skynet/owui.token
chmod 600 /root/.config/skynet/owui.token
unset OWUI_TOKEN
```
Credencial administrativa en texto plano protegido por permisos, rotar/revocar según política; provisionar de nuevo en instalación limpia. No entregar a agentes sin autorización.
API nativa GET /api/v1/system_model/config y /api/v1/chats/config; POST /api/v1/system_model/config/update y POST /api/v1/chats/config. Usar GET/merge/POST completo para preservar otros campos (formularios no son PATCH). Configuración aceptada para prueba manual:
```json
{"SYSTEM_MODEL_PARAMS":{"reasoning_effort":"none","custom_params":{"enable_thinking":false}}}
```
```json
{"ENABLE_CONTEXT_COMPACTION":true,"CONTEXT_COMPACTION_MODEL":"qwen4-base","CONTEXT_COMPACTION_TOKEN_THRESHOLD":98304,"CONTEXT_COMPACTION_TOKEN_CAP":98304,"CONTEXT_COMPACTION_RETENTION_PERCENTAGE":40}
```
Mantener prompt nativo, SYSTEM_MODEL y SYSTEM_MODEL_EXTERNAL vacíos en configuración observada. Títulos, tags, follow-up, autocomplete false; búsqueda y retrieval query generation true, voice mode prompt true. No cambiar otros ajustes inadvertidamente; verificar en nuevo despliegue. Los parámetros auxiliares son globales para tareas del sistema, incluidas consultas; no se limitan a compactación. El modelo compresor debe existir en /api/models; si no existe, detener y resolver conexión.
### Aplicación reproducible (CT UI, root)
```bash
umask 077
python3 <<'PY'
import json, urllib.request
from pathlib import Path
from datetime import datetime
base = "http://127.0.0.1:8080"
token = Path("/root/.config/skynet/owui.token").read_text().strip()
def api(path, data=None):
    req = urllib.request.Request(base+path,
        data=None if data is None else json.dumps(data).encode(),
        headers={"Authorization":"Bearer "+token,"Content-Type":"application/json"},
        method="GET" if data is None else "POST")
    with urllib.request.urlopen(req,timeout=30) as r:
        return json.load(r)
s="/api/v1/system_model/config"
c="/api/v1/chats/config"
system=api(s); chat=api(c)
assert any(m["id"]=="qwen4-base" for m in api("/api/models")["data"])
backup=Path("/root/owui-ctx-backup-"+datetime.now().strftime("%Y%m%d-%H%M%S"))
backup.mkdir(mode=0o700)
for name,data in [("system-model.json",system),("chat-config.json",chat)]:
    (backup/name).write_text(json.dumps(data,indent=2))
print("BACKUP:",backup,flush=True)
params=system.get("SYSTEM_MODEL_PARAMS") or {}
system["SYSTEM_MODEL_PARAMS"]={**params,"reasoning_effort":"none",
    "custom_params":{**(params.get("custom_params") or {}),"enable_thinking":False}}
chat.update(ENABLE_CONTEXT_COMPACTION=True,CONTEXT_COMPACTION_MODEL="qwen4-base",
    CONTEXT_COMPACTION_TOKEN_THRESHOLD=98304,CONTEXT_COMPACTION_TOKEN_CAP=98304,
    CONTEXT_COMPACTION_RETENTION_PERCENTAGE=40)
api(s+"/update",system)
api(c,chat)
assert api(s)["SYSTEM_MODEL_PARAMS"]==system["SYSTEM_MODEL_PARAMS"]
actual=api(c)
for k in chat:
    if "COMPACTION" in k: assert actual[k]==chat[k], k
print("OK: configuración persistida")
PY
```
Adaptación reproducible del script ejecutado (lectura directa de token y asserts adicionales); no ejecutada literalmente en clean install. Si falla segundo POST, posible estado parcial; consultar ambos GET y restaurar backups completos mediante mismos POST. No reinicios requeridos en prueba original. Backups privados, no publicar.
### Smoke manual y continuidad
Usar chat de prueba propio sin ejecución activa, con al menos un intercambio, nunca chat importante. POST /api/v1/chats/{id}/compact con {"model":"qwen4-base"}. Manual conserva último mensaje, no aplica retención automática 40%; guarda contextSummary en checkpoint. Monitorizar journalctl -u skynet-inference -f -o short-iso. Verificar respuesta y exportación saneada; no versionar conversaciones privadas.
Evidencia 08:25:52–54 UTC: ok=true, compacted=true, dropped_messages=1, kept_messages=1, summary_chars=1549, context_usage estimated=451, threshold=98304; 3.448 s. Basalt pp=179, tg=332, 108.6 tok/s, TTFT .4 s, end=stop. Sin thinking budget observado, contador explícito reasoning auxiliar no disponible. Export posterior: contextSummary persistente, contextBreakdown.summary=393, tools=9893, system=766; respuesta normal completion_tokens_details.reasoning_tokens=109; QMD MCP 2 query + 2 get en 1.766 s total de herramientas; respuesta continuó con fuentes locales. La respuesta por sí sola no prueba memoria; desglose sí demuestra contabilización del resumen. Contadores input/prompt/total no equivalentes al contexto instantáneo. La prueba era corta, no demuestra recuperación de contexto largo ni reducción neta.
Estado: manual y continuidad aceptadas funcionalmente; automática configurada, pendiente de uso real. No fabricar 100K tokens ni repetir benchmarks cerrados. Verificar en primera compactación automática real umbral efectivo, latencia, continuidad, reserva de salida y errores. Para la reconstrucción, repetir smoke breve. No introducir compresor propio ni parches.
