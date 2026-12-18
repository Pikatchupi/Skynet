# SKY-MEDIA-PILOT03 — Receta reproducible: Wan 2.2 TI2V 5B en ComfyUI (CT261)

Fecha: 2026-12-19 (ejecución) · Propuesta: `research/SKY-MEDIA-PILOT03-PROPUESTA-20261219.md` (commit `b64dd72`, aprobada por el operador)
Estado: **RECETA EXECUTABLE — FASES 0-2 COMPLETADAS; generación pendiente de ventana GPU**

## 0. Estado verificado (fase 0, 2026-12-18 23:25-23:35 UTC)

- CT261 `comfyui` running en prxsky1, GPU RTX 4060 Ti 16 GB passthrough (`/dev/nvidia0*`), ComfyUI 0.49.0, CUDA OK (PILOT02).
- rootfs 40G (8.5G usados). mp0 `/opt/comfyui-models` **ampliado 32G → 64G** (ver §1).
- Acceso: SSH root@192.168.0.175 con clave dedicada `/root/.hermes/secrets/sky-media-pilot01` (PILOT01). MCP Proxmox para operaciones de host. Sin SSH a CT250 ni al host PVE.
- Plantilla oficial: `Comfy-Org/workflow_templates/templates/video_wan2_2_5B_ti2v.json` (guardada en `pilots/sky-media-pilot03/video_wan2_2_5B_ti2v_official.json`). Nodos nativos ComfyUI 0.49.0; `start_image` de `Wan22ImageToVideoLatent` es opcional → mismo workflow sirve T2V e I2V.

## 1. Ampliación de cuota mp0 (opción A aprobada)

Vía MCP Proxmox (equivalente a `pct resize 261 mp0 64G` en el host):

- `proxmox_resize_container_disk(vmid=261, disk=mp0, size=64G)` → task `UPID:prxsky1:002FBC67:...:resize:261` OK (2026-12-18T23:31:47Z). Online, sin reiniciar el CT.
- Verificación en el guest: `df -h /opt/comfyui-models` → `64G 20G 45G 31%`.
- Rollback: `proxmox_resize_container_disk(vmid=261, disk=mp0, size=32G)` (solo si mp0 vuelve a quedar holgado).

## 2. Modelos (repo oficial Comfy-Org/Wan_2.2, split_files)

Descarga con `curl` dentro del guest (unit systemd `sky-media-pilot03-dl`), destino `/opt/comfyui-models/`:

| Archivo | Bytes esperados | Destino |
|---|---|---|
| `split_files/diffusion_models/wan2.2_ti2v_5B_fp16.safetensors` | 9 999 658 848 | `diffusion_models/` |
| `split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors` | 6 735 906 897 | `text_encoders/` |
| `split_files/vae/wan2.2_vae.safetensors` | 1 409 400 960 | `vae/` |

- Script: `pilots/sky-media-pilot03/` → copiado a `/root/skynet-pilot03/download.sh` en CT261; log `/root/skynet-pilot03/download.log`; manifiesto sha256 `/root/skynet-pilot03/manifest-sha256.txt`.
- Resultado fase 2 (ver evidencia §6): tamaños exactos + sha256.

## 3. Workflows API (generados de la plantilla oficial)

- `workflow_t2v_api.json`: 11 nodos, sin `start_image` (T2V puro), seed 20261218.
- `workflow_i2v_api.json`: 12 nodos, `LoadImage` → `start_image`, seed 20261219, prompt de animación de la imagen de PILOT02.
- Parámetros comunes (plantilla oficial, salvo resolución/seed/prefix): `Wan22ImageToVideoLatent` **704×480×121f** (resolución de primera prueba según propuesta; la plantilla trae 1280×704×121), `KSampler` 20 pasos, cfg 5, `uni_pc`, `simple`, denoise 1, `ModelSamplingSD3` shift 8, `CreateVideo` 24 fps, `SaveVideo` format/codec auto.
- Imagen de entrada I2V: PNG de PILOT02 copiado a `/opt/ComfyUI/input/sky-media-pilot03_input.png`.

## 4. Ejecución (fase 3 — requiere ventana GPU)

Runner autónomo `pilots/sky-media-pilot03/run_pilot03.sh` (copiado a `/root/skynet-pilot03/run_pilot03.sh` en CT261):

1. Arranca ComfyUI transitorio: `systemd-run --unit=skynet-media-pilot03 --uid=comfyui --working-directory=/opt/ComfyUI --property=RuntimeMaxSec=5400 /opt/ComfyUI/.venv/bin/python main.py --listen 127.0.0.1 --port 8188`.
2. Muestreador `/system_stats` cada 5 s → `vram_samples.jsonl` (evidencia VRAM pico).
3. POST `/prompt` workflow T2V → poll `/history/{id}` (≤30 min) → `history_t2v.json`.
4. POST `/prompt` workflow I2V → poll → `history_i2v.json`.
5. `systemctl stop skynet-media-pilot03.service` (ComfyUI queda detenido).
6. Evidencia en `/root/skynet-pilot03/`: `run.log`, respuestas, history, system_stats before/after, listado de output.

Lanzamiento: `ssh root@192.168.0.175 'systemd-run --unit=sky-media-pilot03-run /root/skynet-pilot03/run_pilot03.sh'` (desacoplado del SSH).

**Precondición GPU (operador):** parar el servicio de inferencia de CT250 que sostiene la GPU. Nota 2026-12-18 23:35 UTC: en CT250 el puerto 8080 (salud en PILOT02) ya no escucha; el servicio activo sirve `qwen4-base` en **8134** (backend del propio Hermes). El operador confirma qué unidad parar; restauración con `systemctl start` + health 200 verificado.

## 5. Rollback

- Borrar los 3 archivos Wan (zr-image intacto — opción A no toca modelos existentes).
- Reducir mp0 a 32G: `proxmox_resize_container_disk(vmid=261, disk=mp0, size=32G)`.
- CT261: nada permanente; ComfyUI solo corre como unidad transitoria.

## 6. Evidencia

(Se completará con resultados de la generación: tiempos, VRAM pico, sha256 manifiesto, vídeos generados.)