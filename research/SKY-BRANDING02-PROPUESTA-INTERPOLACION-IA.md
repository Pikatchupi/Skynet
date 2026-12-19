# SKY-BRANDING02 — Propuesta: interpolación de fotogramas con IA

**Fecha:** 2026-12-19 · **Estado:** propuesta, sin instalar nada · **Original:** intacto (sha256 `257ccb…cf7fd`)

## 1. Alcance

Mejorar la fluidez del splash capibara (Open WebUI, 12 keyframes, 352×354, 5960 ms) mediante
interpolación de fotogramas con IA existente. Se evaluaron soluciones ya publicadas; no se
desarrollan codificadores ni herramientas propias. Restricciones vigentes: sin instalar sin
autorización, sin GPU en CT251, sin detener Basalt, sin tocar el branding activo.

## 2. Candidatos evaluados (evidence)

| Solución | Licencia | Estado verificado |
|---|---|---|
| **RIFE / Practical-RIFE** (hzwer) | MIT | Repo activo; v4.26; requiere Python ≤3.11 en el repo oficial |
| **FILM** (Google, ECCV 2022) | Apache 2.0 | ~4.7M params; diseñado para **movimiento grande**; repo TF oficial + ports |
| **ComfyUI nativo RIFE+FILM** | MIT/Apache 2.0 | PR Comfy-Org/ComfyUI **#13258** (merged 2026-04-02, "pytorch only optimized support"); modelos oficiales en HF `Comfy-Org/Frame-Interpolation` (`film_net_fp16.safetensors`, `rife_v4.25/v4.26.safetensors`) → `ComfyUI/models/frame_interpolation/` |
| Fannovel16/ComfyUI-Frame-Interpolation | — | Soporte no-CUDA solo experimental (backend taichi); descartado si hay ruta nativa |
| `pip install rife` / `pip install film-interpolation` | — | **No existen en PyPI** (verificado 2026-12-19 vía pypi.org/pypi JSON); recomendación de runlocalai.co es errónea |
| yuvraj108c/rife-onnx | — | Repo **404**; export ONNX v4.9 sobrevive en HF `ngoqquuyen/facefusion-extras` (no oficial, antiguo) |
| ffmpeg `minterpolate` (sin IA) | — | Ya probado en SKY-BRANDING02: mantiene el corte grande f01→f02 y desalinea la rejilla; descartado |

## 3. Rendimiento en CPU (fuentes: runlocalai.co/tasks/interpolation, benchmark público)

- RIFE CPU: 10–30 fps de salida a **1080p** en CPU moderna 8 núcleos.
- FILM CPU: 5–15 fps a 1080p (2–4× más lento que RIFE, mejor en movimiento grande).
- Nuestro caso: 352×354 ≈ **1/16 de píxeles de 1080p** → estimado: RIFE <1 s/par de
  fotogramas, FILM algunos segundos/par. Necesitamos ~18 frames intermedios (2 por gap × 9
  gaps) + 1 para la transición hero→insignia → **minutos en CPU, sin GPU**.
- Calidad movimiento grande (>30% desplazamiento): RIFE degrada (PSNR 28–34 dB, warping
  visible); FILM mantiene 33–37 dB. **Nuestro contenido (giro capibara espalda→perfil→frontal
  + parpadeo del portal) es exactamente movimiento grande + oclusión** → FILM es la opción de
  calidad; RIFE la de velocidad. Caveat estándar: la interpolación sintetiza "mentiras
  plausibles" con oclusiones; el piloto barato lo mide antes de comprometerse.

## 4. Compatibilidad con nuestra infraestructura

**CT251 (hermes, CPU):** Python 3.13.5; **sin pip** (ensurepip 25.1.1 bootstrap disponible);
sin torch; `onnxruntime` 1.32.0 en PyPI requiere python ≥3.11 → **compatible**; 15 GB disco
libre, 6.4 GB RAM libre. El repo oficial Practical-RIFE pide Python ≤3.11 → **incompatible
con el Python del host** (requeriría venv con python3.11 = más dependencias).

**CT261 (ComfyUI 0.49.0):** ya ejecuta ComfyUI con torch (Wan 2.2 en staging para PILOT03).
Si su versión ≥ abril 2026, los nodos nativos RIFE/FILM (PR #13258) están disponibles y solo
haría falta descargar los safetensors oficiales (decenas de MB). **Pendiente de verificar
versión exacta (read-only).** GPU gestionada por el operador (ventana PILOT03).

## 5. Propuesta concreta (3 opciones, orden recomendado)

1. **OPCIÓN 1 — ComfyUI nativo en CT261 (GPU, ventana del operador).** Verificar versión
   ComfyUI; si incluye #13258: descargar `rife_v4.26.safetensors` y `film_net_fp16.safetensors`
   (HF Comfy-Org/Frame-Interpolation) a `models/frame_interpolation/`; workflow de plantilla
   oficial "Frame Interpolation: FILM or RIFE". Cero custom nodes. Instalación = solo modelos.
   Requiere: aprobación + ventana GPU. Aislamiento: probar primero con copia de la secuencia.
2. **OPCIÓN 2 — CPU en CT251 vía ONNX (sin GPU).** Bootstrap pip (ensurepip) + `onnxruntime`
   (1.32, py≥3.11 ✓) + modelo RIFE ONNX (fuente no oficial HF facefusion-extras v4.9 — riesgo
   de procedencia documentado). Alternativa sin ONNX: venv python3.11 + Practical-RIFE oficial
   (más peso: torch CPU ~1 GB). Estimación: segundos–minutos para 19 frames.
3. **OPCIÓN 3 — fallback sin dependencias.** Pipeline de disolución ffmpeg ya construido y
   verificado (31 frames, 5960 ms exactos, pausa hero intacta): fluidez "crossfade", no
   movimiento real. Cero instalaciones.

## 6. Plan de piloto (cuando se autorice)

1. Interpolar 3 gaps representativos: f01→f02 (cambio de escena), f05→f06 (movimiento medio),
   f09→f10 (frontal+texto) con **RIFE y FILM** (opción 1 o 2 según ventana).
2. Comparar contra baseline de disolución: curva MAD por paso + inspección visual de frames
   intermedios (artefactos de warping en portal/orojo).
3. Elegir método por segmento; ensamblar GIF final con herramientas existentes (verificación
   pendiente: delays variables por frame con el encoder GIF de ffmpeg; fallback gifsicle bajo
   aprobación). El original y el activo de CT257 no se tocan en ningún paso.

## 7. Conclusión

Existe soporte maduro y de licencia permisiva (MIT/Apache 2.0) para interpolación RIFE/FILM,
incluida integración nativa en ComfyUI. CPU es viable para este caso (resolución minúscula,
~19 pares). Recomendación: **Opción 1** si la ventana GPU y la versión de ComfyUI lo permiten;
**Opción 2** como ruta CPU autónoma; **Opción 3** como piso garantizado. FILM para los gaps de
movimiento grande; RIFE donde el movimiento sea moderado. Decidir tras piloto de 3 gaps.

## 8. Estado de verificación (2026-12-19, presupuesto de ejecución agotado)

Verificado (read-only):
- CT261 accesible con clave dedicada `/root/.hermes/secrets/sky-media-pilot01` (root@192.168.0.175).
  Servicio `comfyui` **inactive**; CT running (uptime 10h50m), 8 cores, 32 GB RAM (31 libres),
  disco 21% → recursos sobran para RIFE/FILM en CPU a 352×354.
- Modelos oficiales confirmados en HF `Comfy-Org/Frame-Interpolation`:
  `frame_interpolation/film_net_fp16.safetensors`, `rife_v4.26.safetensors` (+ variantes
  lite/heavy y v4.25). Ruta destino: `ComfyUI/models/frame_interpolation/`.
- Nota operativa: varios intentos SSH con claves erróneas dispararon fail2ban en CT261
  (baneo temporal ~10 min, resuelto solo; sin cambios en CT261 ni CT251).

Pendiente (no ejecutado por límite de presupuesto):
- Verificar versión exacta de ComfyUI en CT261 contra PR #13258 (abril 2026) y grep de los
  nodos nativos RIFE/FILM en el código fuente; la doc oficial menciona a la vez soporte
  nativo (PR) y "custom nodes" en la plantilla → confirmar en la máquina.
- Arranque temporal de ComfyUI en modo CPU (`--cpu`), descarga de `rife_v4.26.safetensors` y
  prueba FILM (ojo: `film_net_fp16.safetensors` es fp16; torch CPU tiene soporte fp16
  limitado — posible fallo esperado de FILM en CPU; RIFE v4.26 es la apuesta segura en CPU).
- Piloto comparativo 3 gaps (f01→f02, f05→f06, f09→f10) RIFE vs FILM vs disolución.

Decisión provisional bajo la regla del operador ("si ninguna mejora claramente el original,
conservar el GIF actual"): **se conserva el GIF actual** (original, sha256 `257ccb…cf7fd`);
ninguna alternativa IA ha demostrado aún mejora visual verificada. La ruta de prueba queda
documentada arriba para ejecutarla en la siguiente ventana.