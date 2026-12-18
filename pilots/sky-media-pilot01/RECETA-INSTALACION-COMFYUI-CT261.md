# Receta reproducible — ComfyUI nativo en LXC Debian 13 (patrón SKY-MEDIA-PILOT01)

Plantilla de instalación repetible para un CT de laboratorio en prxsky1. Sustituir N por el VMID libre, IP_CANDIDATA por la IP revalidada y NOMBRE_DNS por el nombre aprobado. Fechas/versiones de dic-2026; revalidar plantillas disponibles antes de usar.

## 0. Revalidación (solo lecturas, obligatoria)
- MCP proxmox_get_next_vmid(N) → libre.
- phpIPAM GET subnets/<id>/addresses/ → IP_CANDIDATA libre.
- MikroTik GET /ip/arp → IP_CANDIDATA ausente (comprobar CUARTO octeto del subnet real).
- MikroTik GET /ip/dhcp-server/lease → sin lease de IP_CANDIDATA.
- ping IP_CANDIDATA → sin respuesta (host inexistente).
- MCP list_storage_content(storage=local, content=vztmpl) → plantilla Debian deseada presente.
- Capacidad libre del storage destino ≥ rootfs + modelos.
Cualquier conflicto: parar y conciliar; no sobreescribir.

## 1. Reserva IP (phpIPAM, requiere aprobación)
POST https://ipadm.pika.com.es/api/herminio/addresses/
{"subnetId": <id>, "ip": "IP_CANDIDATA", "hostname": "<nombre>", "description": "<proyecto> - LXC <N> prxsky1"}
Esperar 201 + id; verificar con GET. Auth por fichero de cabeceras (nunca inline).

## 2. Creación + arranque del CT (MCP proxmox-skynet, requiere aprobación)
proxmox_create_container:
  node=prxsky1, vmid=N, ostemplate=local:vztmpl/debian-13-standard_13.x-1_amd64.tar.zst,
  hostname=<nombre>, unprivileged=true, cores=8, memory=32768, swap=2048,
  rootfs_storage=<storage>, rootfs_size_gb=40,
  mount_points=[{path:/opt/comfyui-models, storage:<storage>, size_gb:32}],
  nets=[{name:eth0, bridge:vmbr0, ip:IP_CANDIDATA/24, gw:192.168.0.254}],
  nameserver=192.168.0.254, searchdomain=pika.com.es, pool=SKYNET-LAB,
  onboot=false, start=true, ssh_public_keys=<clave pública dedicada>,
  description="<proyecto>"
NOTAS:
- Sin features/nesting salvo necesidad demostrada (aprobación aparte).
- Bug PVE #7864: con pool+tags la creación devuelve 403 VM.Config.Options → crear sin tags y añadir después con update_container_config (tags=["<tag>"]) usando digest lock.
- Verificar config (get_container_config) antes/frente al arranque; arrancar con control_container_power si start=false.
- Inesperado: WARN "Systemd 257... nesting" es informativo en Debian 13; el CT arranca sin nesting.

## 3. Acceso SSH con verificación de identidad
- ssh-keyscan -t ed25519 IP_CANDIDATA y comparar el fingerprint con el host key registrado por PVE en el log de la tarea de creación (fuente confiable). Solo tras coincidencia: añadir a known_hosts y conectar con clave dedicada (privada 0600, nunca sale del operador).

## 4. DNS interno (MikroTik /ip/dns/static, requiere aprobación)
- PRE-CHECK: GET /ip/dns/static (inventario completo; nombre inexistente).
- PUT {"name":"NOMBRE_DNS","address":"IP_CANDIDATA","type":"A","ttl":"1d","comment":"<proyecto> - piloto reversible"} → 201 + Location (.id).
- POST-CHECK: GET y comparar inventario completo (solo debe faltar/añadir el registro nuevo).
- A directo para servicios no publicados; CNAME→npm.pika.com.es solo si el servicio pasa por NPM (fuera del alcance de este patrón). DELETE solo por ID.

## 5. Instalación ComfyUI (dentro del CT, vía SSH)
apt-get update && apt-get install -y git python3-venv python3-pip curl ca-certificates
git clone --depth 1 --branch v0.49.0 https://github.com/comfyanonymous/ComfyUI.git /opt/ComfyUI   # versión a validar; registrar commit
python3 -m venv /opt/ComfyUI/.venv
/opt/ComfyUI/.venv/bin/pip install torch torchvision torchaudio --extra-index-url https://download.pytorch.org/whl/cu130
# CPU-only: verificar wheel cp313 disponible; torch.cuda.is_available() debe ser False sin GPU
cd /opt/ComfyUI && .venv/bin/pip install -r requirements.txt
mkdir -p /opt/comfyui-models/diffusion_models /opt/comfyui-models/text_encoders /opt/comfyui-models/vae

## 6. Modelo (ejemplo Z-Image-Turbo bf16, Apache 2.0)
Base: https://huggingface.co/Comfy-Org/Z-Image-Turbo/resolve/main/split_files/
- diffusion_models/z_image_turbo_bf16.safetensors (~12.31 GB)
- text_encoders/qwen_3_4b.safetensors (~8.04 GB)
- vae/ae.safetensors (~0.34 GB)
curl -fL --retry 3 -o <destino> <URL>  (descarga en background con log + fichero status)
sha256sum <los 3> | tee /root/pilot01/model_sha256.txt  (registrar)

## 7. Exposición de modelos y servicio systemd
/opt/ComfyUI/extra_model_paths.yaml:
  comfyui_models:
      base_path: /opt/comfyui-models
      diffusion_models: diffusion_models
      text_encoders: text_encoders
      vae: vae
Usuario dedicado: useradd --system --shell /usr/sbin/nologin comfyui
chown -R comfyui:comfyui /opt/ComfyUI/temp /opt/ComfyUI/output /opt/ComfyUI/user /opt/ComfyUI/input
# OJO: /opt/ComfyUI/temp DEBE ser escribible por el usuario del servicio o el arranque falla (PermissionError)
/etc/systemd/system/comfyui.service:
  [Unit] Description=ComfyUI (<proyecto>) After=network-online.target Wants=network-online.target
  [Service] Type=simple User=comfyui Group=comfyui WorkingDirectory=/opt/ComfyUI
  ExecStart=/opt/ComfyUI/.venv/bin/python main.py --cpu --listen 127.0.0.1 --port 8188
  Restart=on-failure NoNewPrivileges=true ProtectSystem=full ProtectHome=true PrivateTmp=true
  ReadWritePaths=/opt/ComfyUI/output /opt/ComfyUI/user /opt/ComfyUI/input
  [Install] WantedBy=multi-user.target
systemctl daemon-reload && systemctl start comfyui
# --cpu explícito para pruebas CPU-only; al hacer handoff GPU se reevalúa el flag.

## 8. Smoke CPU (sin inferencia)
- systemctl is-active comfyui; ss -ltn | grep 8188 (solo 127.0.0.1).
- curl http://127.0.0.1:8188/system_stats → versiones y argv con --cpu.
- Log: "Adding extra search path" para las carpetas del volumen; nodos del modelo en /object_info.
- Parar servicio tras verificar si el piloto no debe quedar expuesto (systemctl stop comfyui).

## 9. Cierre
- Documentar versiones, comandos, incidencias y sha256 en research/<PROYECTO>-RESULTS-<fecha>.md.
- git pull --ff-only; commit; push; verificar push (HEAD == origin/main).
- Rollback (aprobación separada): stop CT; DELETE phpIPAM id; DELETE DNS id; destroy del CT solo por operador (MCP sin destroy).