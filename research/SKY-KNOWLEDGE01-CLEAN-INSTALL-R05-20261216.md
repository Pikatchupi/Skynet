# SKY-KNOWLEDGE01 — Instalación limpia: comandos, versiones y configuraciones (HERMES-INGESTION-05)
Fecha: 2026-12-16. Host: CT255 "haystack" (prxsky1), GPU RTX4060Ti 16GB. LAB/POC.
Fuentes de evidencia: install-uv.sh, mineru-install.log, mineru-requirements.lock, run.sh,
mineru-config.yaml, runbook C05 (2538e13), checkpoint R04 (f0d1f12), verificaciones R05 in situ.

## 1. Gestor de entornos: uv 0.13.15
- Instalador: `install-uv.sh` (script oficial uv, APP_VERSION="0.13.15") conservado en
  $BASE=/opt/haystack/experiments/qmd-structure/k24-converters. Binario resultante:
  /root/.local/bin/uv → `uv 0.13.15 (x86_64-unknown-linux-gnu)` (verificado R05).
- Evidencia de uso: mineru-install.log registra "Resolved 115 packages" y construcción de
  jieba==0.42.1 durante la instalación del venv.

## 2. Venv MinerU (evidenciado)
- Entorno: `$BASE/mineru` sobre Python 3.12.16 (mineru-install.log: "Using Python 3.12.16
  environment at: $BASE/mineru"). `python --version` → Python 3.12.16 (verificado R05).
- Instalación desde lock: 115 paquetes resueltos e instalados (mineru-requirements.lock,
  115 líneas; log de instalación termina con la lista "+ paquete==versión").
- Reconstrucción estándar (comandos no conservados literalmente en history; forma típica uv,
  marcada como reconstrucción, NO verificada byte a byte):
  `uv venv --python 3.12 $BASE/mineru`
  `uv pip install --python $BASE/mineru/bin/python -r $BASE/mineru-requirements.lock`

## 3. Versiones fijadas (mineru-requirements.lock, 115 paquetes)
Clave (verificadas R05 en venv/lock):
- mineru==4.4.6 · docvortex==0.8.9 · mineru-vl-utils==2.1.0
- onnxruntime==1.32.0 · numpy==2.5.5 · openai==2.54.0 · modelscope==1.40.3 · pypdf==7.2.0
- gradio==6.33.0 · fastapi==0.168.0 · cryptography==51.0.1
Lock completo: $BASE/mineru-requirements.lock (copiar el archivo íntegro; es la fuente de verdad).

## 4. Configuración de conversión (fase 1)
- `$RUN/mineru-config.yaml`:
  ```yaml
  model:
    source: huggingface
    small_backend: onnx
    onnx_device: gpu
  ```
  Exportar `MINERU_CONFIG=$RUN/mineru-config.yaml` antes de mineru-kit.
- Launcher (run.sh c04g-volume-20261216-155429, conservado): por documento
  ```
  $BASE/mineru/bin/mineru-kit parse <PDF> --tier advanced --ocr-mode txt --pages all \
      --format zip --output outputs/<doc>.zip
  ```
  Validación: RC=0 + `python -m zipfile -t <zip>`; registro en results.tsv.
  ADVERTENCIA: run.sh deriva RUN de su propio directorio y sobrescribe outputs/results.tsv;
  campañas nuevas → directorio/run propio o reutilizar ZIPs.
- Modelos: descargados de Hugging Face durante la campaña (log models-standard-download.log);
  en instalación limpia se descargan de nuevo en el primer parse (requiere red).
- Auditoría: `$BASE/mineru/bin/python audit-volume.py <run_dir>`.

## 5. Posproceso (fase 2) — sin GPU del CT255
- LLM: qwen4-base en CT250 Basalt, `http://192.168.0.164:8134/v1`.
  Health: `curl -s http://192.168.0.164:8134/v1/models` (verificado R05: model loaded, n_ctx 131072).
- Config: api_key="***", enable_thinking=False, max_concurrency=1;
  temperaturas nativas cells 0.1 / titles 0.7; sin patch de prompts.
- Interfaces version-pinned (docvortex.schema.MiddleJson, mineru.config.LLMAidedConfig/
  LLMAidedFeaturesConfig, mineru.backend.postprocess.llm_aided, mineru.render.markdown).
- Serialización: to_dict(skip_defaults=True) + roundtrip MiddleJson.from_dict.

## 6. title_leveling.py — estado del parche (crítico para instalación limpia)
Referencia verificada contra checkpoint R04 (research/SKY-KNOWLEDGE01-HERMES-R04-CLOSURE-20261216.md):
- ARCHIVO RESTAURADO (original; estado correcto del venv): SHA256
  09ba367f6f8e1ae230e7c4c88ab739809845744d9e6b9b21b5adf95a7c351607
  (site-packages/mineru/backend/postprocess/title_leveling.py). Checkpoint: "operator verified".
- PARCHE C05 (causa de niveles 7/8 fuera de rango): SHA256
  65321bd03859803b80583a013f298995ae31a694c0ca43a5db8a72ef19a5982b
  (quedó en la copia cacheada UV; checkpoint: "UV cached copy matched patch evidence").
- R04: `uv cache clean mineru` nativo eliminó 735 archivos; no queda title_leveling.py en la
  caché UV; hash del instalado sin cambios (= 09ba367f...); import mineru OK; sin reinstalación.
- REGLA (checkpoint: "Never carry patch into clean install"): una instalación limpia NO debe
  contener el parche 65321bd0.... El nativo del paquete es el original restaurado (09ba367f...
  en el venv verificado). Si un entorno "limpio" presenta 65321bd0..., NO es limpio.
- Los defectos de niveles 7/8 que motivaron el parche (oracle-db_19c_performance-tuning 2/16,
  postgresql 6/150) son conocidos y se documentan, no se tapan con parches.

## 7. Checklist de verificación post-instalación limpia
1. `uv --version` → 0.13.15.
2. `$BASE/mineru/bin/python --version` → 3.12.x (objetivo 3.12.16).
3. `$BASE/mineru/bin/python -m pip list` ⊇ versiones §3 (mineru 4.4.6, docvortex 0.8.9,
   mineru-vl-utils 2.1.0, onnxruntime 1.32.0).
4. `sha256sum .../mineru/backend/postprocess/title_leveling.py` → NUNCA 65321bd0... (ese es el
   parche). Referencia del original restaurado verificado: 09ba367f... (checkpoint R04).
5. `$BASE/mineru/bin/python -c "import mineru, docvortex"` OK.
6. Health Basalt: `curl -s http://192.168.0.164:8134/v1/models` devuelve qwen4-base.
7. Smoke de conversión (opcional, requiere GPU libre y Basalt sin carga): un PDF pequeño →
   RC0 + ZIP íntegro. NO ejecutar dentro de fase 2 cerrada sin autorización.

## 8. Conectividad segura (sin exponer claves)
- Acceso CT255: `ssh -i ~/.ssh/skynet-ingestion_ed25519 -o BatchMode=yes root@192.168.0.170`
  (único puerto abierto: 22; sin exec por API PVE ni guest agent).
- Repo Pikatchupi/Skynet (GitHub privado): clone en CT255:/opt/skynet-repo, remote
  git@github-skynet:Pikatchupi/Skynet.git (SSH alias con IdentityFile propia).
  Lectura sin tocar working tree: `git fetch origin main && git show origin/main:<path>`.
- Endpoints internos: Basalt CT250 192.168.0.164:8134/v1 (LLM posproceso); 9119/9120 son del
  gateway/dashboard Hermes (no usar para esta fase).
- Ninguna clave privada se copia ni registra en este documento.

## Addenda CLEAN INSTALL 20/12 — requisitos GPU que faltaban en resumen R05
Fuente histórica obligatoria: [K24-G1](QMD-K24-GPU-VULKAN-20261214.md) y [K24-G2D](QMD-K24-GPU-ADVANCED-20261214.md). R05 no era una receta completa de userspace GPU. Reproducir la versión NVIDIA coherente con driver host (620.70.06 en prxsky1 a fecha 20/12), libcuda1, libnvidia-ml1, libvulkan1, nvidia-vulkan-icd, libegl-nvidia0, libegl1, nvidia-egl-icd; vulkan-tools diagnóstico. No nvidia-egl-common como corrección ni driver kernel/toolkit en LXC. Passthrough NVIDIA dev0–6 incl. DRI renderD129/card2 según K24-G1 (verificar mapeo real tras reboot). Verificar registro EGL 10_nvidia.json y `VK_DRIVER_FILES=/usr/share/vulkan/icd.d/nvidia_icd.json vulkaninfo --summary` con GPU discreta NVIDIA, no llvmpipe. Exportar además de MINERU_CONFIG: `MINERU_MODEL_ONNX_DEVICE=gpu` y `VK_DRIVER_FILES=/usr/share/vulkan/icd.d/nvidia_icd.json`. En logs de parse comprobar ONNX WebGpuExecutionProvider activo, no CPU-only; policy gpu de llama.cpp no prueba por sí sola offload efectivo. CT270 20/12 replicó fallos K24-G1 en dos timeouts; tras completar EGL operador confirma vulkaninfo PASS con RTX4060Ti driver620.70.06, api1.4.357. No implica parse o calidad DocVortex candidato validada. [Receta vigente y control de versión](../clean-install/containers/knowledge/README.md).
