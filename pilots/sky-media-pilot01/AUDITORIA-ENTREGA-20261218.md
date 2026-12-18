# SKY-MEDIA-PILOT01 — auditoría de entrega A1/A2 (2026-12-18)

Estado: entrega CPU y aprovisionamiento aceptados; auditoría posterior por operador desde prxsky1, exclusivamente lectura. No se repitió el smoke ni hubo inferencia, GPU, publicación NPM, reinicio o cambio de ACL. Base documental b2679d67bf6ba6b0a1b4d8106889487a877c7d62. Complementa [RESULTS](../../research/SKY-MEDIA-PILOT01-RESULTS-20261218.md) y [receta](RECETA-INSTALACION-COMFYUI-CT261.md); prevalece sobre afirmaciones incompatibles.

## Estado vivo del operador
- CT261 running, amd64, Debian 13.6 trixie, kernel 7.0.14-28-pve, unprivileged=1, onboot=0, 8 cores, 32768 MiB, swap 2048 MiB, tag pilot01. Sin configuración de GPU ni nesting visible.
- IP 192.168.0.175/24, vmbr0, MAC BC:24:11:73:B8:7D, DNS/gateway 192.168.0.254, searchdomain pika.com.es. IPAM/DNS no reconsultados en A1/A2: IDs 67/*17 del informe anterior, no nueva validación.
- tank-sata02 rootfs 40G (8.3G usados/32G disponibles), mp0 modelos 32G (20G usados/13G disponibles), según df -h. No modificar.
- ComfyUI Git 81ede5430d11d1b4020e8bf0d84fbf990896696e, tag v0.49.0; git status --short vacío. Python 3.13.5. Servicio inactive/disabled; puerto 8188 libre; usuario comfyui, directorios input/output/temp/user propiedad comfyui:comfyui.
- Basalt .164:8134 /health HTTP 200, status ok, qwen4-base loaded=true, max_context 131072, loading=false. No intervención.
- Artefactos observados /root/pilot01: model_sha256.txt (301 bytes), torch_install.log (14676 bytes), model_download.status (9 bytes). No apareció el freeze indicado en RESULTS; se obtuvo directamente mediante pip freeze --all.

## Configuración efectiva
/opt/ComfyUI/extra_model_paths.yaml:
```yaml
comfyui_models:
    base_path: /opt/comfyui-models
    diffusion_models: diffusion_models
    text_encoders: text_encoders
    vae: vae
```

/etc/systemd/system/comfyui.service (lectura directa):
```ini
[Unit]
Description=ComfyUI (SKY-MEDIA-PILOT01 - CPU-only pilot)
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=comfyui
Group=comfyui
WorkingDirectory=/opt/ComfyUI
ExecStart=/opt/ComfyUI/.venv/bin/python main.py --cpu --listen 127.0.0.1 --port 8188
Restart=on-failure
NoNewPrivileges=true
ProtectSystem=full
ProtectHome=true
PrivateTmp=true
ReadWritePaths=/opt/ComfyUI/output /opt/ComfyUI/user /opt/ComfyUI/input

[Install]
WantedBy=multi-user.target
```

## Modelos y recuperación
Tamaños observados: diffusion_models/z_image_turbo_bf16.safetensors 12309866400 bytes; text_encoders/qwen_3_4b.safetensors 8044982048 bytes; vae/ae.safetensors 335304388 bytes.
Manifiesto leído del CT y coincidente con RESULTS (no se recalcularon hashes en A2):
```
2407613050b809ffdff18a4ac99af83ea6b95443ecebdf80e064a79c825574a6  diffusion_models/z_image_turbo_bf16.safetensors
6c671498573ac2f7a5501502ccce8d2b08ea6ca2f661c458e708f36b36edfc5a  text_encoders/qwen_3_4b.safetensors
afc8e28272cd15db3919bacdb6918ce9c1ed22e96cb12c4d5ed0fba823529e38  vae/ae.safetensors
```
En futura reconstrucción recuperar desde revisión inmutable del repositorio Comfy-Org/Z-Image-Turbo, aún por identificar; contrastar con hashes anteriores mediante sha256sum -c desde /opt/comfyui-models antes de admitir los pesos. No afirmar revisión inmutable ni disponibilidad futura demostradas.

## Python: inventario literal pip freeze --all
No es lock reproducible con hashes ni fija índices/procedencia de wheels. pip check: No broken requirements found. Import torch: 2.16.0+cu132, torch.version.cuda=13.2, torch.cuda.is_available()=False. El freeze reporta torch==2.16.0 sin sufijo; no asumir que pip instalará el mismo wheel. Resolución original desde extra-index cu130; recuperar origen/pin exactos y comprobar compatibilidad del driver antes de GPU. No reinstalar ahora.
```text
aiohappyeyeballs==2.7.1
aiohttp==3.14.5
aiosignal==1.4.0
alembic==1.20.1
annotated-doc==0.0.7
annotated-types==0.8.0
anyio==4.16.0
attrs==26.1.0
av==19.1.0
blake3==1.0.12
certifi==2026.11.20
charset-normalizer==3.5.3
click==8.5.1
comfy-aimdo==0.6.2
comfy-angle==0.1.1
comfy-kitchen==0.2.44
comfyui-embedded-docs==0.5.20
comfyui-workflow-templates-core==0.3.425
comfyui-workflow-templates-json==0.1.160
comfyui-workflow-templates-media-api==0.3.84
comfyui-workflow-templates-media-assets-01==0.1.48
comfyui-workflow-templates-media-assets-02==0.1.36
comfyui-workflow-templates-media-assets-03==0.1.16
comfyui-workflow-templates-media-image==0.3.160
comfyui-workflow-templates-media-other==0.3.229
comfyui-workflow-templates-media-video==0.3.101
comfyui_frontend_package==1.61.21
comfyui_workflow_templates==0.11.135
cuda-bindings==13.5.1
cuda-pathfinder==1.10.0
cuda-toolkit==13.2.2
einops==0.8.2
filelock==4.6.2
frozenlist==1.8.0
fsspec==2026.9.0
h11==0.16.0
hf-xet==1.8.2
httpcore2==2.18.1
httpx2==2.18.1
huggingface_hub==2.8.0
idna==3.22
Jinja2==3.1.6
kernels==0.19.3
kornia==0.9.2
kornia_rs==0.2.0
Mako==1.4.3
markdown-it-py==4.4.0
MarkupSafe==3.0.4
mdurl==0.1.2
mpmath==1.3.0
multidict==7.3.0
networkx==3.7
numpy==2.5.5
nvidia-cublas==13.4.3.11
nvidia-cuda-cccl==13.3.5.0.6
nvidia-cuda-cupti==13.2.86
nvidia-cuda-nvrtc==13.2.86
nvidia-cuda-runtime==13.2.86
nvidia-cudnn-cu13==9.28.1.4
nvidia-cufft==12.2.0.57
nvidia-cufile==1.17.1.22
nvidia-cusolver==12.2.0.11
nvidia-cusparse==12.7.10.12
nvidia-cusparselt-cu13==0.8.1.post1
nvidia-nccl-cu13==2.32.3
nvidia-nvjitlink==13.5.79
nvidia-nvshmem-cu13==3.8.0
nvidia-nvtx==13.2.86
packaging==26.4
pillow==13.0.0
pip==25.1.1
propcache==0.5.4
psutil==7.2.2
pydantic==2.14.4
pydantic-settings==2.16.4
pydantic_core==2.50.5
Pygments==2.21.0
PyOpenGL==4.0.0
python-dotenv==1.2.4
PyYAML==6.0.5
regex==2026.12.10
requests==2.34.2
rich==15.0.0
safetensors==0.8.0
scipy==1.18.1
sentencepiece==0.2.3
setuptools==84.2.1
shellingham==1.5.4
simpleeval==1.0.8
spandrel==0.4.2
SQLAlchemy==2.1.10
sympy==1.14.0
tokenizers==0.23.3
tomlkit==0.15.3
torch==2.16.0
torchaudio==2.11.1
torchsde==0.2.6
torchvision==0.29.2
tqdm==4.70.2
trampoline==0.1.2
transformers==5.27.1
triton==3.9.0
truststore==0.10.5
typer==0.29.4
typing-inspection==0.4.5
typing_extensions==4.16.0
urllib3==2.8.1
yarl==1.25.1
```

## Systemd degraded: evidencia y tratamiento
Unidades fallidas dev-mqueue.mount, run-lock.mount, tmp.mount. Log: /dev/mqueue busy o ya montado; /tmp: tmpfs already mounted on /dev/shm, reintentos exit status 32. findmnt --target muestra /dev (tmpfs) para /dev/mqueue, /run (tmpfs) para /run/lock y raíz ZFS para /tmp, no montajes individuales efectivos; /tmp y /run/lock 1777 y existentes. No se ha demostrado causa raíz ni impacto fuera del smoke previamente satisfactorio. No enmascarar unidades, no habilitar nesting ni elevar privilegios para eliminar un aviso. Registrar como desviación de baseline LXC Debian 13; revisar si afecta otro rol o prueba de reinicio.

## Cierre y pendientes
- Aceptar entrega funcional del piloto; no declarar validación GPU, receta completamente reproducible ni idempotencia. No repetir campaña.
- Para futura receta estándar: separar create con start=false, verificar config, start explícito (en plan/resultado existía start=true; no afirmar secuencia reproducida). Workaround crear sin tags y etiquetar luego observado; atribución bug PVE #7864 pendiente de contraste. Comprobar IP/DHCP/ARP/DNS/CTID/storage, no inferir disponibilidad solo por ping. Preparar directorios antes de chown, incluir temp y preservar servicio disabled al cierre cuando corresponda.
- Para reconstrucción multimedia: resolver revisión modelo, pin de wheels, registrar artefactos/procedencia, verificar hashes y pruebas; no bloquear clean install por multimedia.
- Próximo trabajo: SKY-PROVISION01 + SKY-HERMES-APPROVAL01; investigar mecanismos nativos persistentes y autorización hasta entrega, sin desactivar guardas globales. Pruebas posteriores requieren alcance aprobado; ACL de protección del núcleo y canales móviles pendientes.
