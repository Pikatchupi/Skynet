# SKY-BRANDING02 — Piloto VFI en CPU: resultados (CT261, ComfyUI nativo RIFE/FILM)

**Fecha:** 2026-12-19/20 · **Estado:** piloto completado; GIF original intacto; decisión de ensamblaje pendiente del operador.

## 1. Verificación de soporte nativo (read-only, CT261)

- ComfyUI **v0.49.0** (commit `81ede54`, 2026-12-14) — posterior a la PR Comfy-Org/ComfyUI #13258 (abril 2026).
- Nodos nativos presentes: `comfy_extras/nodes_frame_interpolation.py` (`FrameInterpolationModelLoader`, `FrameInterpolate`) + implementaciones `comfy_extras/frame_interpolation_models/{ifnet,film_net}.py`. RIFE=IFNet (MIT), FILM=Apache 2.0.
- Interfaz: loader(`model_name`) → `FrameInterpolate(interp_model, images, multiplier 2-16)`; N frames → (N−1)×multiplier+1. En CPU el loader usa **fp32** (`should_use_fp16` false en cpu) → el modelo FILM fp16 oficial se ejecuta upcasteado a fp32 sin problema.
- **No se actualizó ComfyUI ni se instalaron custom nodes.**

## 2. Modelos oficiales descargados (autorizados)

HF `Comfy-Org/Frame-Interpolation` → `/opt/ComfyUI/models/frame_interpolation/`:

| Archivo | Bytes | sha256 |
|---|---|---|
| `rife_v4.26.safetensors` | 22 674 688 | `151874592c877740e5db11522f4514df569eeafb0a0fcb2696f16e9e8d317c94` |
| `film_net_fp16.safetensors` | 68 882 302 | `f226e51375dc839d4b40e5c3d63da560dd1ea1c962364ec78f5adf2d05db05c0` |

## 3. Ejecución CPU (sin GPU)

- Arranque transitorio (patrón PILOT03): `systemd-run --unit=sky-branding02-vfi --uid=comfyui --working-directory=/opt/ComfyUI /opt/ComfyUI/.venv/bin/python main.py --listen 127.0.0.1 --port 8188 --cpu`.
- Evidencia CPU-only: log `Device: cpu`, `Set vram state to: DISABLED`, `Total VRAM 32768 MB` (RAM del sistema); `system_stats.json` en evidencia.
- 3 gaps × 2 modelos, `multiplier=2` (1 intermedio por gap), frames 352×354: f01→f02 (portal/rayos), f05→f06 (capibara), f09→f10 (frontal + texto SKYNET ONLINE).
- **Resultados: 6/6 success** (ver `results.jsonl`). Tiempos: ≤2 s por trabajo con resolución de poll de 2 s (incluye carga de modelo en el primero de cada familia); torch 2.16, 8 cores, 32 GB RAM.
- Workflows API construidos inline por el runner: `LoadImage×2 → ImageBatch → FrameInterpolationModelLoader + FrameInterpolate → SaveImage`, payload envuelto `{"prompt": …, "client_id": …}` (schema 0.49.0 verificado en PILOT03).

## 4. Evaluación visual (3 strips + 6 GIFs en `entrega/vfi/`)

- **g01_02 (portal/rayos):** ambos intermedios plausibles; FILM más fluido, RIFE con leve distorsión de rayos y blur menor. Sin ghosting significativo.
- **g05_06 (capibara):** RIFE limpio y suave (algo más blando); FILM muestra warping/ghosting leve en bordes de personaje/texto. **RIFE gana en la escena de identidad del personaje.**
- **g09_10 (frontal + texto):** ambos limpios, texto intacto; FILM ligeramente más nítido.
- Común: intermedios levemente menos nítidos que los originales (esperable en síntesis de movimiento). Sin deformaciones graves del personaje ni del texto.

## 5. Restauración y restricciones

- Servicio `comfyui`: **inactive** (estado inicial restaurado); unidad transitora detenida y `reset-failed`; 0 procesos `main.py`.
- Cumplido: sin actualizar ComfyUI, sin custom nodes, sin interpoladores propios, sin modificar CT251 (solo entrega de artefactos en workspace existente), sin GPU, Basalt intacto, GIF original intacto (sha256 `257ccb23…` verificado).
- Evidencia en CT261: `/root/sky-branding02-vfi/` (results.jsonl, system_stats.json, comparativa/, frames, scripts) y PNGs en `/opt/ComfyUI/output/VFI_*`.

## 6. Procedimiento reproducible

1. `pilots/sky-branding02-vfi/run_vfi_pilot.py` (stdlib) — copia a CT261, frames en `/opt/ComfyUI/input/sky-branding02-vfi/`, modelos en `models/frame_interpolation/`.
2. Arranque `--cpu` con `systemd-run` (sección 3), espera `/system_stats` 200.
3. Ejecutar runner; verdicts estrictos (`status_str=success` + `completed=true` + outputs).
4. `pilots/sky-branding02-vfi/montage_vfi.py` (PIL del venv) — strips + GIFs comparativos.
5. `systemctl stop sky-branding02-vfi && systemctl reset-failed sky-branding02-vfi`.

## 7. Recomendación

- **Modelo: RIFE v4.26** (MIT, 22,7 MB vs 68,9 MB de FILM, misma velocidad ~≤2 s/gap en CPU). Razón: en la escena del capibara (identidad del personaje, prioridad del encargo) RIFE es el único limpio; FILM warpea bordes de personaje/texto. FILM queda como opción para escenas de portal/texto si se quisiera mixto.
- **La interpolación IA mejora claramente la continuidad** respecto a los cortes duros del original (intermedios plausibles en los 3 gaps probados, sin artefactos mayores) — el piloto demuestra el principio.
- **Pendiente de decisión del operador:** el GIF final mejorado (keyframes + intermedios con delays variables 110 ms/2330 ms) requiere un herramienta GIF de delays variables por frame. Opciones: (a) aprobar `gifsicle` (estándar, pequeño) y ensamblar; (b) aceptar timing constante (rompe el diseño de pausa); (c) **conservar el GIF actual y cerrar el piloto** — regla del operador si no se aprueba (a). Ninguna de las rutas modifica el activo de CT257.

## 8. Ensamblaje completo (autorizado 2026-12-20)

El operador autorizó el ensamblaje y la instalación de `gifsicle` en CT261 (no en CT251). Se interpolaron **los 11 gaps completos** (no solo los 3 del piloto) con ambos modelos.

- **Inferencia:** 22/22 jobs OK (11 gaps × 2 modelos), `multiplier=2`, CPU-only; total 44,2 s, máx 2,15 s por job (poll 2 s). Prefijo `VFI2_*` en `/opt/ComfyUI/output/`; resultados en `results_vfi2.jsonl`.
- **Secuencia:** 23 frames = 12 keyframes originales + 11 intermedios (K1 M1 K2 M2 … K11 M11 K12).
- **Timing (esquema documentado):** delays en cs — K1–K10 = 16, M1–M10 = 17, **K11 = 233 (pausa intencionada de 2330 ms intacta)**, M11 = 17, K12 = 16 → suma 596 cs = **5960 ms exactos** (idéntico al original). Cada segment original de 330 ms se reparte 160 ms de keyframe + 170 ms de movimiento; resolución 352×354 conservada.
- **Transparencia:** el GIF original usa paleta global con índice de transparencia (34) y ~0,5 % de píxeles transparentes (máscara no estática). Esquema: paleta global del original reutilizada; keyframes con su alpha original exacto; intermedios con alpha = min(alpha_i, alpha_{i+1}); `gifsicle --disposal=2 -O3`. gifsicle remapeó el índice transparente (34→131) de forma coherente; verificado: frame 0 con 600 px transparentes = original.
- **Particularidad CT261:** el build de gifsicle 1.96 falla al escribir fichero de salida directamente ("No such file or directory"); workaround: salida por stdout con redirección. Solo afecta a CT261.
- **Verificación (PIL readback):** RIFE y FILM — 23 frames, 5960 ms total, lista de delays exacta, tRNS presente, 352×354. Tamaños: RIFE 1 053 405 B, FILM 1 109 251 B (original 656 370 B).
- **Entregables** (`/root/skynet-branding02/entrega/`): `skynet-splash-original.gif` (sha256 `257ccb23…` sin cambios), `skynet-splash-RIFE.gif` (sha256 `b192130c…`), `skynet-splash-FILM.gif` (sha256 `ada49dce…`). **El GIF de producción (CT257) NO ha sido sustituido.**
- **Scripts reproducibles:** `pilots/sky-branding02-vfi/run_vfi_full.py` (inferencia 22 jobs) y `assemble_gifs.py` (ensamblaje + verificación). Servicio `comfyui` restaurado a `inactive`; 0 procesos `main.py`.