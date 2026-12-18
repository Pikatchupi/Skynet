# SKY-MEDIA-PILOT01 — Plan consolidado v2 (EJECUTADO)

Estado: APROBADO por el operador (texto, 2026-12-18) y EJECUTADO el 2026-12-18. Resultados: research/SKY-MEDIA-PILOT01-RESULTS-20261218.md. Receta reproducible: pilots/sky-media-pilot01/RECETA-INSTALACION-COMFYUI-CT261.md. CT261 idle, servicio comfyui detenido (disabled).
Contrato: research/SKY-MEDIA-PILOT01-MISSION-20261218.md

## Cambios v2 respecto a v1
1. Creación/arranque del CT ya NO es impedimento del operador: MCP expone create_container (con ssh_public_keys), control_container_power (start), update_container_config, get_next_vmid. Sin exec ni destroy (coherente con "sin borrados ni ejecución remota").
2. Corrección ARP: la comprobación v1 usó el octeto equivocado. Evidencia v2: GET /ip/arp MikroTik Oviedo, cuarto octeto 161–190 (2026-12-18): activos .164–.174 y .190 con MAC; .175 ausente. La afirmación v1 "ARP 0.161–0.190 vacía" se descarta.
3. Revalidación obligatoria IP+CTID justo antes de aprovisionar (sección propia).
4. Sin nesting=1: ComfyUI es nativo, sin Docker ni contenedores anidados. Solo se plantearía ante fallo demostrado, con aprobación aparte.
5. Registro DNS interno incorporado (MikroTik /ip/dns/static, convención Skynet).
6. Inyección de clave SSH pública en la creación (ssh_public_keys); desaparece el pct exec del operador.
7. Restricciones Basalt/GPU/NPM/producción: sin cambios.

## Recursos (revalidados 2026-12-18, solo lecturas)
- CTID 261 libre (MCP get_next_vmid: free). Hostname comfyui, pool SKYNET-LAB (existe), unprivileged, onboot 0.
- Plantilla: local:vztmpl/debian-13-standard_13.6-1_amd64.tar.zst (verificada presente en prxsky1).
- 8 vCPU, 32 GiB RAM, swap 2048 (techo contrato 48 GiB).
- rootfs 40G tank-sata02 + mp0 modelos 32G tank-sata02 → /opt/comfyui-models. Total 72 GiB ≤ 80 GiB presupuesto. Sin bind mounts host.

## Direccionamiento
- IP 192.168.0.175/24, gw 192.168.0.254, DNS 192.168.0.254, searchdomain pika.com.es.
- phpIPAM subnet 28 (GET 200 revalidado 2026-12-18): registrados .161/.162/.168/.171/.190; .175 libre.
- ARP corregido (MikroTik, cuarto octeto): .175 ausente; vecinos del bloque activos pero no en conflicto.
- Incertidumbre: phpIPAM incompleto (8 guests PVE sin registro; 3 registros sin guest PVE). Acreditada vía aprobación del operador.

## Revalidación previa al aprovisionamiento (inmediatamente antes de ejecutar)
1. MCP get_next_vmid(261) → debe seguir libre; si no, parar.
2. phpIPAM GET subnets/28/addresses/ → .175 debe seguir libre; si hay conflicto, parar y conciliar (no sobreescribir).
3. GET /ip/arp MikroTik → .175 ausente.
4. Comprobar capacidad libre de tank-sata02 (≥72 GiB).

## Operaciones que requieren autorización (v2)
1. phpIPAM POST https://ipadm.pika.com.es/api/herminio/addresses/
   Payload: {"subnetId": 28, "ip": "192.168.0.175", "hostname": "comfyui", "description": "ComfyUI pilot SKY-MEDIA-PILOT01 - LXC 261 prxsky1"}
   Verificar ID devuelto. Rollback: DELETE del registro creado (aprobación separada).
2. Creación+arranque CT vía mcp__proxmox_skynet__proxmox_create_container:
   node=prxsky1, vmid=261, ostemplate=local:vztmpl/debian-13-standard_13.6-1_amd64.tar.zst, hostname=comfyui, unprivileged=true, cores=8, memory=32768, swap=2048, rootfs_storage=tank-sata02, rootfs_size_gb=40, mount_points=[{path:/opt/comfyui-models, storage:tank-sata02, size_gb:32}], nets=[{name:eth0, bridge:vmbr0, ip:192.168.0.175/24, gw:192.168.0.254}], nameserver=192.168.0.254, searchdomain=pika.com.es, pool=SKYNET-LAB, tags=["pilot01"], onboot=false, start=true, description="SKY-MEDIA-PILOT01 ComfyUI pilot", ssh_public_keys=<clave ed25519 dedicada, pública>.
   Sin features (ni nesting). Arranque verificado con get_container + SSH CT251→CT261.
3. DNS interno (MikroTik Oviedo, skill mikrotik-management, escritura SOLO /ip/dns/static con aprobación):
   PRE-CHECK: GET /ip/dns/static (inventario completo + confirmar que el nombre no existe).
   PUT /rest/ip/dns/static {"name":"comfyui.pika.com.es","address":"192.168.0.175","type":"A","comment":"SKY-MEDIA-PILOT01 - LXC 261 prxsky1 - piloto reversible"}
   Esperar 201 + Location (.id). POST-CHECK: GET y comparar inventario completo.
   A directo (no CNAME→NPM): el piloto no se publica vía NPM. Solo DNS interno; sin DNS público ni proxy.
   (Alternativa skynet.pika.com.es según ROADMAP NET01-B: diseño no configurado; la convención vigente es <servicio>.pika.com.es.)

## Acceso
Clave ed25519 dedicada en CT251: /root/.hermes/secrets/sky-media-pilot01 (privada 0600, no sale del contenedor). La pública se inyecta en la creación vía ssh_public_keys. Posterior: SSH CT251→CT261 (misma bridge vmbr0). Sin credenciales root de host.

## Instalación (autónoma tras acceso) — sin cambios v1
- ComfyUI v0.49.0 (release oficial 2026-12-15, Comfy-Org/ComfyUI), clone con tag, commit registrado. Sin custom nodes.
- Debian 13 Python 3.13, venv aislado /opt/ComfyUI/.venv.
- torch: pip install torch torchvision torchaudio --extra-index-url https://download.pytorch.org/whl/cu130 (doc oficial ComfyUI; CPU-only en este CT sin GPU; verificar wheel cp313 en ejecución).
- pip install -r requirements.txt, versiones registradas.
- Modelo único: Z-Image-Turbo bf16 (Apache 2.0, 6B, 8 pasos, 16 GB VRAM). Repo oficial Comfy-Org/Z-Image-Turbo:
  - split_files/diffusion_models/z_image_turbo_bf16.safetensors 12.31 GB → models/diffusion_models/
  - split_files/text_encoders/qwen_3_4b.safetensors 8.04 GB → models/text_encoders/
  - split_files/vae/ae.safetensors 0.34 GB → models/vae/
  Total ≈20.7 GB, sha256 registrado. Exposición vía extra_model_paths.yaml al volumen /opt/comfyui-models.
- systemd: usuario dedicado sin privilegios, bind local 127.0.0.1:8188.
- Humo CPU: arranque + /system_stats + rutas/modelos; sin inferencia; sin reclamar validación GPU; parar servicio tras verificar.

## Límites respetados (v2)
Sin tocar Basalt/CT250, GPU, VM103, CT900, producción, NPM, firewall/NAT, ni configuración/permisos de Hermes. Sin exec ni borrado vía MCP. Sin DNS público ni publicación proxy. DNS interno limitado a la operación 3.

## Documentación
research/SKY-MEDIA-PILOT01-RESULTS-20261218.md + recetas en pilots/sky-media-pilot01/. git pull --ff-only previo; sin force push; primer push verificado. Secretos solo por ruta.

## Rollback (aprobación separada previa)
- Parar CT vía MCP control_container_power (stop).
- DELETE registro phpIPAM (ID exacto) y DELETE registro DNS (ID exacto de Location).
- Borrado del contenedor: el MCP no expone destroy → acción del operador (pct destroy 261 --purge) o dejarlo detenido. Solo recursos del piloto.