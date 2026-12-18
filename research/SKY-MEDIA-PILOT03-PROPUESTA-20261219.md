# SKY-MEDIA-PILOT03 — PROPUESTA: vídeo local con Wan 2.2 TI2V 5B en CT261

- **Estado:** PROPUESTA preparada 2026-12-19 00:30 CET. **No ejecutada.** Ninguna descarga, instalación, ampliación de almacenamiento ni parada de Basalt realizada; todo requiere autorización del operador.
- **Antecedentes:** [PILOT01](SKY-MEDIA-PILOT01-RESULTS-20261218.md) (ComfyUI 0.49.0 instalado, CPU-only) y [PILOT02](SKY-MEDIA-PILOT02-20261219.md) (CUDA PASS, Z-Image-Turbo 1024×1024 en 52.67 s, RTX 4060 Ti 16GB).
- **Objetivo:** generar vídeo local (texto-a-vídeo y foto-a-vídeo) con **Wan 2.2 TI2V 5B** en el ComfyUI de CT261, reutilizando la pila ya validada, sin tocar producción.

## 1. Estado verificado (solo lectura, 2026-12-18/19)

| Elemento | Estado verificado |
| --- | --- |
| CT261 comfyui | Running, Debian 13, 8 cores, 32 GiB RAM, rootfs `tank-sata02:subvol-261-disk-0` 40G usada 8.49 GiB (≈31.5 GiB libres) |
| mp0 `/opt/comfyui-models` | `subvol-261-disk-1` cuota 32G; ≈20.7 GB usados por Z-Image-Turbo (PILOT01/02) → **≈11 GiB libres** (re-verificar con `df` en fase 0) |
| GPU | RTX 4060 Ti 16GB (Ada sm_89) en `/dev/nvidia0`; passthrough `dev0–dev3` configurado en CT261; driver host 620.70.06, CUDA UMD 13.5; **exclusiva con Basalt CT250** (mismo dispositivo) |
| Software | ComfyUI **0.49.0** (= último release oficial, v0.49.0 publicado 2026-12-15), torch 2.16+cu132, CUDA validada en PILOT02; bibliotecas driver ya instaladas |
| Pool `tank-sata02` | 54.5/899 GiB usados (6.1%), **845 GiB libres** en el pool (la limitación es la cuota del subvol, no el pool) |
| Red/servicio | `comfyui.pika.com.es` → 192.168.0.175; servicio ComfyUI detenido por diseño (arranque transitorio bajo demanda) |

## 2. Modelo oficial: Wan 2.2 TI2V 5B

- **Fuente oficial:** `Wan-AI/Wan2.2-TI2V-5B` (HuggingFace), licencia **Apache-2.0**. Modelo híbrido T2V+I2V con un solo modelo; **720P a 24 FPS** (1280×704 u 704×1280); VAE Wan2.2 con compresión 16×16×4.
- **Pesos para ComfyUI (repackaged oficial):** `Comfy-Org/Wan-2.2`, subcarpeta `split_files/` (tamaños exactos vía API HF, consultados 2026-12-18):

| Archivo | Destino en CT261 (vía `extra_model_paths.yaml`) | Tamaño |
| --- | --- | --- |
| `diffusion_models/wan2.2_ti2v_5B_fp16.safetensors` | `/opt/comfyui-models/diffusion_models/` | 9 999 658 848 B (≈10.0 GB) |
| `text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors` | `/opt/comfyui-models/text_encoders/` | 6 735 906 897 B (≈6.7 GB) |
| `vae/wan2.2_vae.safetensors` | `/opt/comfyui-models/vae/` | 1 409 400 960 B (≈1.4 GB) |

- **Total necesario: ≈18.1 GB.** Alternativas de text encoder: `umt5_xxl_fp16` (11.4 GB, no recomendado) o `umt5_xxl_int8_convrot` (5.7 GB). No existe variante fp8 del difusión 5B en el repo oficial (solo fp16); las cuantizadas fp8/int8 del repo son de los modelos 14B.
- URLs de descarga (resolve/main del repo oficial):
  - `https://huggingface.co/Comfy-Org/Wan-2.2/resolve/main/split_files/diffusion_models/wan2.2_ti2v_5B_fp16.safetensors`
  - `https://huggingface.co/Comfy-Org/Wan-2.2/resolve/main/split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors`
  - `https://huggingface.co/Comfy-Org/Wan-2.2/resolve/main/split_files/vae/wan2.2_vae.safetensors`

## 3. Compatibilidad con RTX 4060 Ti 16GB

- **Documentación oficial ComfyUI** (docs.comfy.org/tutorials/video/wan/wan2_2, §"Wan2.2 TI2V 5B Hybrid Version Workflow Example"): *"The Wan2.2 5B version should fit well on 8GB vram with the ComfyUI native offloading."* → con 16GB hay holgura amplia.
- La implementación de referencia de Wan-AI indica ≥24GB VRAM con offload para su script Python; **no es nuestra vía**. La vía ComfyUI nativa (fp16 + offloading automático) es la que aplica el requisito de ~8GB. corroboración comunitaria independiente (recetas 4070 Ti 12GB, junio 2026) coincide.
- Ada sm_89 + driver 620.70.06 + CUDA UMD 13.5 + torch cu132: sin impedimentos (la misma pila ya pasó PILOT02 con Z-Image BF16).
- **Restricción real:** la GPU es exclusiva con Basalt (CT250). La generación exigirá parar temporalmente `skynet-inference-ada02.service` con aprobación explícita y restaurarlo al terminar (protocolo ya ensayado en PILOT02).

## 4. Workflow nativo

- Soporte nativo en ComfyUI (`comfy_extras/nodes_wan.py` presente en v0.49.0); **no se necesitan custom nodes**.
- Plantilla oficial: tutorial docs.comfy.org Wan2.2, sección "Wan2.2 TI2V 5B Hybrid Version Workflow Example" (workflow descargable de la página; T2V e I2V con el mismo modelo). En fase 2 se importa, se guarda copia en `pilots/sky-media-pilot03/workflows/` y se documentan los parámetros exactos (resolución 1280×704, 24 fps, duración/frames por defecto de la plantilla).
- Salida de vídeo con nodos nativos de ComfyUI (sin VideoHelperSuite).

## 5. Almacenamiento — punto bloqueante (decisión del operador)

Necesario ≈18.1 GB; libre en mp0 ≈11 GiB → **no cabe sin decisión previa**. Opciones:

| Opción | Descripción | Ventaja | Riesgo/coste |
| --- | --- | --- | --- |
| **A (recomendada)** | Ampliar cuota mp0 32G→64G (`pct resize` o GUI PVE; solo metadata, no mueve datos) | El pool tiene 845 GiB libres; reversible (la cuota se puede reducir después) | Requiere autorización explícita de ampliación |
| B | Borrar los modelos Z-Image-Turbo (20.7 GB, artefactos PILOT01/02) | Cabe en el espacio actual | Pierde reproducibilidad de PILOT01/02; acción destructiva |
| C | Mover Z-Image a otro almacenamiento existente (p. ej. `/mnt/modelos` de CT250) | Conserva ambos conjuntos | Mover 20.7 GB; requiere aprobación y verificación |
| D | Descargar los modelos al rootfs (≈31.5 GiB libres) | Cabe sin ampliar nada | Rompe el diseño de PILOT01 (modelos fuera del rootfs); no recomendado |

No se ejecuta ninguna opción sin autorización. Mientras tanto no hay descarga posible.

## 6. Receta reproducible (fases con puertas de aprobación)

**Fase 0 — Precheck (solo lectura, con autorización):** `df -h /opt/comfyui-models` y `df -h /` en CT261; `nvidia-smi` como `comfyui`; estado de Basalt en CT250; registrar todo. No modificar nada.

**Fase 1 — Modelos (requiere: decisión de almacenamiento §5 + autorización de descarga):** descargar los 3 archivos de §2 con `curl -L --fail -o` a sus destinos; calcular y registrar `sha256sum`; comprobar que no se tocaron los modelos Z-Image existentes. Tiempo estimado de descarga: según ancho de banda (≈18 GB).

**Fase 2 — Workflow:** importar la plantilla oficial TI2V 5B (§4), guardar copia en el repo, anotar parámetros (resolución, fps, frames, steps, sampler) y preparar el prompt de prueba. Solo lectura/escritura en `pilots/sky-media-pilot03/`.

**Fase 3 — Ejecución con exclusividad GPU (requiere: autorización de parada de Basalt):**
1. Parar `skynet-inference-ada02.service` en CT250 (operador aprueba; registrar estado previo).
2. Arrancar ComfyUI transitorio en CT261 con el patrón PILOT02 (`systemd-run -p Type=simple`, `--listen 127.0.0.1 --port 8188`, usuario `comfyui`).
3. Enviar el workflow por `POST /prompt` (primero T2V; I2V solo si existe imagen de entrada disponible según §5).
4. Hacer polling a `/history/{prompt_id}`; guardar el MP4 en `/opt/ComfyUI/output/`, log de nodos, tiempo y uso de VRAM (`nvidia-smi` durante la generación).
5. Detener el servicio transitorio; **restaurar Basalt** y verificar `/health` de CT250 (qwen4-base, 131072) antes de cerrar.

**Fase 4 — Registro:** documentar resultados en `research/SKY-MEDIA-PILOT03-RESULTADOS-<fecha>.md` (tiempo, VRAM pico, frames, veredicto visual) y commit/push al repo.

**Rollback:** borrar los 3 archivos descargados (`rm`), detener cualquier servicio transitorio, reducir la cuota de mp0 si se amplió y no se usó. Basalt: restauración documentada en PILOT02. Ningún cambio afecta a VM103, CT900, MikroTik, NPM, phpIPAM, DNS ni Hermes.

## 7. Límites explícitos de esta propuesta

- NO se ha ampliado almacenamiento, NO se han descargado modelos, NO se han instalado componentes, NO se ha detenido Basalt.
- La propuesta se revisará con el operador antes de cualquier ejecución (mañana 2026-12-19).

## 8. Preguntas abiertas para la revisión

1. ¿Opción de almacenamiento A/B/C/D? (recomendada A)
2. ¿Ventana y aprobación para parar Basalt durante la generación?
3. ¿Primer caso de prueba: solo T2V, o también I2V con alguna imagen Z-Image existente (depende de la respuesta 1)?

## 9. Evidencia consultada (2026-12-18/19)

- API HuggingFace `Comfy-Org/Wan-2.2` y `Wan-AI/Wan2.2-TI2V-5B` (tamaños exactos de archivos, licencias, capacidades 720P/24FPS).
- docs.comfy.org/tutorials/video/wan/wan2_2 (tutorial oficial Wan2.2 en ComfyUI; requisito ~8GB VRAM con offloading nativo).
- GitHub comfyanonymous/ComfyUI: release v0.49.0 (2026-12-15) y `comfy_extras/nodes_wan.py` (soporte nativo).
- MCP Proxmox (solo lectura): estado CT261, config CT261 (passthrough GPU), uso de `tank-sata02`.
- PILOT01/PILOT02 en el repo (commit 8096890/5f025ad) y guía maestra de clean install.