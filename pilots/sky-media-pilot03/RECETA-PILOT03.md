# SKY-MEDIA-PILOT03 — Receta reproducible: Wan 2.2 TI2V 5B en ComfyUI (CT261)

Fecha: 2026-12-19 · Propuesta: `research/SKY-MEDIA-PILOT03-PROPUESTA-20261219.md` (commit `b64dd72`, aprobada por el operador)
Estado: **Fases 0-2 completadas; runner v2 con correcciones pre-ejecución; generación pendiente de ventana GPU** (gestiona el operador desde Proxmox).

## 0. Estado verificado (fase 0, 2026-12-18 23:25-23:35 UTC)

- CT261 `comfyui` running en prxsky1, GPU RTX 4060 Ti 16 GB passthrough (`/dev/nvidia0*`), ComfyUI 0.49.0, CUDA OK (PILOT02).
- rootfs 40G (8.5G usados). mp0 `/opt/comfyui-models` **ampliado 32G → 64G** (ver §1).
- Acceso: SSH root@192.168.0.175 con clave dedicada `/root/.hermes/secrets/sky-media-pilot01` (PILOT01). MCP Proxmox para operaciones de host. Sin SSH a CT250 ni al host PVE.
- Plantilla oficial: `Comfy-Org/workflow_templates/templates/video_wan2_2_5B_ti2v.json` (guardada en `pilots/sky-media-pilot03/video_wan2_2_5B_ti2v_official.json`). Nodos nativos ComfyUI 0.49.0; `start_image` de `Wan22ImageToVideoLatent` es opcional → mismo workflow sirve T2V e I2V.

## 1. Ampliación de cuota mp0 (opción A aprobada)

Vía MCP Proxmox (equivalente a `pct resize 261 mp0 64G` en el host):

- `proxmox_resize_container_disk(vmid=261, disk=mp0, size=64G)` → task `UPID:prxsky1:002FBC67:...:resize:261` OK (2026-12-18T23:31:47Z). Online, sin reiniciar el CT.
- Verificación en el guest: `df -h /opt/comfyui-models` → `64G 20G 45G 31%`.
- **Reducción de vuelta: NO garantizada — ver §5 (rollback).**

## 2. Modelos (repo oficial Comfy-Org/Wan_2.2, split_files)

Descarga con `curl` dentro del guest (unit systemd `sky-media-pilot03-dl`), destino `/opt/comfyui-models/`:

| Archivo | Bytes esperados | Destino | sha256 |
|---|---|---|---|
| `split_files/diffusion_models/wan2.2_ti2v_5B_fp16.safetensors` | 9 999 658 848 | `diffusion_models/` | `456f9013…feca1e` (manifiesto) |
| `split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors` | 6 735 906 897 | `text_encoders/` | manifiesto |
| `split_files/vae/wan2.2_vae.safetensors` | 1 409 400 960 | `vae/` | manifiesto |

- Script: `download.sh` en `/root/skynet-pilot03/` (CT261); log `/root/skynet-pilot03/download.log`; manifiesto `/root/skynet-pilot03/manifest-sha256.txt`.
- Resultado fase 2: los 3 tamaños coinciden exactamente con HF (23:34-23:38 UTC). Z-Image intacto (opción A no toca modelos existentes).

## 3. Workflows API (generados de la plantilla oficial, corregidos a schema 0.49.0)

Tres workflows en formato API nativo (`pilots/sky-media-pilot03/`):

| Archivo | Uso | Resolución | Frames | Seed |
|---|---|---|---|---|
| `workflow_i2v_corto_api.json` | smoke test I2V corto | 480×480 | 49 (~2.04 s @24fps) | 20261220 |
| `workflow_t2v_api.json` | T2V original | 704×480 | 121 (~5 s @24fps) | 20261218 |
| `workflow_i2v_api.json` | I2V original (imagen PILOT02) | 704×480 | 121 (~5 s @24fps) | 20261219 |

Parámetros comunes (plantilla oficial): `KSampler` 20 pasos, cfg 5, `uni_pc`, `simple`, denoise 1; `ModelSamplingSD3` shift 8; `CreateVideo` **24 fps** (input `fps`); `SaveVideo` format/codec `auto`, prefix `SKY-MEDIA-PILOT03_<lbl>`. Prompt positivo: el de la plantilla oficial (T2V) / prompt de animación de la escena de PILOT02 (I2V); negativo: el de la plantilla oficial.

**Correcciones aplicadas al convertir la plantilla UI → API (verificadas contra el código fuente instalado 0.49.0 en CT261):**
- `CreateVideo` usa el input **`fps`**, no `frame_rate` (`comfy_extras/nodes_video.py`).
- `LoadImage` solo requiere **`image`**; el widget `upload` era de UI (`nodes.py:1747`).
- El payload de `/prompt` debe ir envuelto: `{"prompt": <wf>, "client_id": ...}` (`server.py:1211`).
- Validación cruzada automática de los 11-12 nodos contra los INPUT_TYPES reales: sin campos extra ni faltantes.

Imagen de entrada I2V: PNG de PILOT02 en `/opt/ComfyUI/input/sky-media-pilot03_input.png`.

## 4. Ejecución (fase 3 — requiere ventana GPU, la gestiona el operador)

Runner autónomo v2 `pilots/sky-media-pilot03/run_pilot03.sh` (copiado a `/root/skynet-pilot03/run_pilot03.sh` en CT261):

1. Construye payloads `{"prompt": ..., "client_id": "sky-media-pilot03"}` desde los 3 workflows.
2. Arranca ComfyUI transitorio: `systemd-run --unit=skynet-media-pilot03 --uid=comfyui --working-directory=/opt/ComfyUI --property=RuntimeMaxSec=5400 /opt/ComfyUI/.venv/bin/python main.py --listen 127.0.0.1 --port 8188`.
3. Muestreador `/system_stats` cada 5 s → `vram_samples.jsonl` (evidencia VRAM pico; timestamps por muestra).
4. Ejecuta en orden: **i2v_corto** (smoke, timeout 10 min) → **t2v** (30 min) → **i2v** (30 min).
5. **Criterio de éxito por trabajo (no basta una entrada en history):**
   - POST `/prompt` HTTP 200 y `prompt_id` presente (si no: se registra `error`/`node_errors` de la respuesta).
   - Poll `/history/{id}`: `status.status_str == "success"` **y** `status.completed == true` **y** `outputs` no vacío.
   - **Fichero de vídeo nuevo en `/opt/ComfyUI/output/`** con el prefix del trabajo y tamaño > 0 (diff de listados antes/después).
   - Si `status_str == "error"`: se capturan los `messages` como evidencia y el trabajo falla.
6. **Limpieza ante error/timeout**: `trap cleanup EXIT` mata el muestreador, hace `systemctl stop skynet-media-pilot03` y `reset-failed`. ComfyUI queda siempre detenido al terminar (éxito o fallo).
7. Evidencia en `/root/skynet-pilot03/`: `run.log`, `response_<lbl>.json`, `httpcode_<lbl>.txt`, `history_<lbl>.json`, `out_before/after_<lbl>.txt`, `system_stats_before/after.json`, `vram_samples.jsonl`. Exit code 0 solo si los 3 trabajos pasan.

Lanzamiento (cuando el operador confirme GPU libre): `ssh root@192.168.0.175 'systemd-run --unit=sky-media-pilot03-run /root/skynet-pilot03/run_pilot03.sh'` (desacoplado del SSH).

**Precondición GPU:** el operador para la inferencia de CT250 desde Proxmox y la restaura al terminar (gestión exterior a Hermes). Nota 2026-12-18 23:35 UTC: en CT250 el puerto 8080 (salud en PILOT02) ya no escucha; `qwen4-base` sirve en **8134** (backend del propio Hermes).

## 5. Rollback (corregido — no presuponer que Proxmox permite reducir)

La ampliación 32G→64G está verificada (task OK). **La reducción de vuelta NO está verificada y puede no estar soportada** por `pct resize`/API de Proxmox en ZFS; además, con los modelos Wan presentes el uso real (~37G) supera los 32G originales, de modo que reducir a 32G sería imposible sin borrarlos primero. Procedimiento correcto:

1. **Borrar los 3 archivos Wan** en `/opt/comfyui-models/` (libera ~17G; uso vuelve a ~20G). Recuperables re-descargando (§2) — no destructivo.
2. Intentar reducir la cuota a 32G **solo con dry-run primero**: `proxmox_resize_container_disk(vmid=261, disk=mp0, size=32G, dry_run=true)` y después real. Si la API lo rechaza o `zfs` se niega, **dejar mp0 en 64G**: es una cuota inofensiva (el pool tiene ~845G libres) y la reducción puede hacerse en el host con `zfs set quota` (operador) o no hacerse.
3. **Nunca reducir por debajo del uso actual** (ZFS lo rechazaría y es irrelevante para el piloto).
4. CT261: nada permanente más; ComfyUI solo corre como unidad transitoria y queda detenido al finalizar.
5. Z-Image y el resto de modelos existentes: no se tocan en ningún caso (opción A).

## 6. Evidencia

(Se completará con los resultados de la generación: tiempos por trabajo, VRAM pico de `vram_samples.jsonl`, sha256 del manifiesto, ficheros de vídeo y sus tamaños.)

## 7. Correcciones pre-ejecución (2026-12-19, solicitadas por el operador)

1. **Payload `/prompt`**: envuelto en `{"prompt": ..., "client_id": ...}` — verificado en `server.py:1211` del 0.49.0 instalado. (v1 enviaba el workflow pelado.)
2. **Campos de nodos corregidos** contra schemas reales: `CreateVideo.fps` (antes `frame_rate`), `LoadImage.image` sin `upload`.
3. **Verificación de éxito reforzada**: `status_str=success` + `completed=true` + `outputs` no vacíos + fichero de vídeo presente en disco; una entrada en history no cuenta como éxito.
4. **Limpieza garantizada** en error/timeout vía `trap EXIT` (muestreador + unidad ComfyUI).
5. **Prueba corta I2V añadida** (480×480, 49 frames, 24 fps, ~2 s) como primer trabajo smoke; los workflows originales 704×480×121 se conservan sin cambios de resolución.
6. **Rollback de almacenamiento corregido** (§5): no se presupone que Proxmox/ZFS permita reducir la cuota; procedimiento con dry-run y alternativa documentada.
7. Validación automática de los 3 workflows contra los INPUT_TYPES del 0.49.0 instalado: sin campos extra/faltantes.