# SKY-MEDIA-PILOT01 — Resultados (EJECUTADO 2026-12-18)

Misión: evaluar Hermes como operador de infraestructura autónomo preparando instalación nativa de ComfyUI en LXC Debian 13 (prxsky1), validación CPU-only; validación GPU queda para handoff posterior.
Aprobación: operador, por texto, 2026-12-18 (ops 1-3 del PLAN.md v2 + instalación + modelo + configuración + validación CPU + documentación GitHub). Parada del servicio autorizada expresamente después.
Contrato: research/SKY-MEDIA-PILOT01-MISSION-20261218.md. Plan: pilots/sky-media-pilot01/PLAN.md (v2). Receta: pilots/sky-media-pilot01/RECETA-INSTALACION-COMFYUI-CT261.md.

## 1. Revalidación previa (solo lecturas, 2026-12-18)
- CTID 261 libre (MCP get_next_vmid: free). Pool SKYNET-LAB existe. Plantilla local:vztmpl/debian-13-standard_13.6-1_amd64.tar.zst presente (124 MiB).
- IP 192.168.0.175 libre: phpIPAM subnet 28 (GET 200; registrados .161/.162/.168/.171/.190), DHCP MikroTik (28 leases, ninguna .175), ARP corregido (GET /ip/arp, CUARTO octeto 161-190: activos .164–.174 y .190 con MAC; .175 ausente).
- CORRECCIÓN v1→v2: la comprobación ARP de la campaña anterior usó el octeto equivocado; su evidencia se descartó y se rehízo.
- Ping .175: sin respuesta (host inexistente, esperado). Nombre DNS comfyui.pika.com.es libre en /ip/dns/static.
- Sin conflictos → ejecución autorizada.

## 2. Operaciones de infraestructura
- Op1 phpIPAM: POST addresses/ → 201, registro id 67 (192.168.0.175, hostname comfyui, descripción del piloto), verificado por GET.
- Op2 CT261 vía MCP mcp__proxmox_skynet__proxmox_create_container:
  - Parámetros: node prxsky1, vmid 261, ostemplate debian-13-standard_13.6-1_amd64, hostname comfyui, unprivileged, cores 8, memory 32768, swap 2048, rootfs tank-sata02:40G, mount point /opt/comfyui-models tank-sata02:32G, eth0 vmbr0 192.168.0.175/24 gw 192.168.0.254, nameserver 192.168.0.254, searchdomain pika.com.es, pool SKYNET-LAB, onboot false, start true, ssh_public_keys (clave ed25519 dedicada). SIN nesting (sin necesidad demostrada).
  - INCIDENCIA: primera creación 403 "Permission check failed (/vms/261, VM.Config.Options)" — bug conocido PVE #7864 (tags + privilegios de pool en create). Resolución dentro del alcance: recrear sin tags y añadir tags=["pilot01"] después vía update_container_config con digest lock (80968907e237ccc11cae3e06861b6b1e2dad67ae). Sin ampliar permisos.
  - Config verificada ANTES de arrancar (get_container_config): coincide con plan aprobado. MAC hwaddr BC:24:11:73:B8:7D.
  - Arranque verificado (get_container: running). WARN "Systemd 257 detected... nesting": informativo, nesting no habilitado; CT opera correctamente.
- Op3 DNS interno (MikroTik Oviedo, /ip/dns/static): PUT → 201, id *17: comfyui.pika.com.es A 192.168.0.175 ttl 1d (convención del inventario) comment "SKY-MEDIA-PILOT01 - LXC 261 prxsky1 - piloto reversible". PRE-CHECK (nombre libre) y POST-CHECK (20→21 registros, solo el nuevo, ninguno modificado). Resolución verificada desde CT251: comfyui.pika.com.es → 192.168.0.175. A directo (no CNAME→NPM): el piloto no se publica vía NPM. Solo DNS interno; sin DNS público ni proxy.

## 3. Acceso SSH con verificación de identidad
- Clave dedicada: /root/.hermes/secrets/sky-media-pilot01 (privada 0600, no sale de CT251); pública inyectada en la creación vía ssh_public_keys.
- Identidad verificada contra fuente confiable: fingerprint ed25519 presentado por .175 (ssh-keyscan) coincide con el registrado por PVE en el log de creación: SHA256:Y9ooAAlOOcg/oLm4FEWj/3zp4Q3P3Au7fZcqjnb5QM4 (también ecdsa SHA256:4IDlwxcfGUSekLmpZu2cEYghil/eEv7DAIsOFQUtlZk, rsa SHA256:0/y1ODOlMYSUH0PfbTjD6wPxW4HEVccV1bNDLA3KvtY). Añadido a known_hosts.
- SSH root@192.168.0.175 operativo. INCIDENCIA menor: systemctl is-system-running = degraded por dev-mqueue.mount, run-lock.mount, tmp.mount en failed — cosmético, típico de plantilla Debian en LXC; sin impacto en ComfyUI.

## 4. Instalación (CT261)
- ComfyUI v0.49.0: git clone --depth 1 --branch v0.49.0 https://github.com/comfyanonymous/ComfyUI.git /opt/ComfyUI → commit 81ede5430d11d1b4020e8bf0d84fbf990896696e. Sin custom nodes.
- venv /opt/ComfyUI/.venv: Python 3.13.5, pip 25.1.1.
- torch: pip install torch torchvision torchaudio --extra-index-url https://download.pytorch.org/whl/cu130 → torch 2.16.0+cu132 (wheel cp313), torchvision 0.29.2, torchaudio 2.11.1. torch.cuda.is_available() = False (CT sin GPU; esperado). Nota: el índice cu130 resolvió build +cu132.
- pip install -r requirements.txt: OK (comfyui-frontend-package 1.61.21, workflow-templates 0.11.135, transformers 5.27.1, safetensors 0.8.0, etc. — freeze completo en /root/pilot01 del CT).

## 5. Modelo Z-Image-Turbo (descarga completa, sin inferencia)
Fuente: https://huggingface.co/Comfy-Org/Z-Image-Turbo (resolve/main/split_files/...). Destino: /opt/comfyui-models (mp0 32G), expuesto vía extra_model_paths.yaml.
- diffusion_models/z_image_turbo_bf16.safetensors 12,309,866,400 B — sha256 2407613050b809ffdff18a4ac99af83ea6b95443ecebdf80e064a79c825574a6
- text_encoders/qwen_3_4b.safetensors 8,044,982,048 B — sha256 6c671498573ac2f7a5501502ccce8d2b08ea6ca2f661c458e708f36b36edfc5a
- vae/ae.safetensors 335,304,388 B — sha256 afc8e28272cd15db3919bacdb6918ce9c1ed22e96cb12c4d5ed0fba823529e38
Total ≈20.7 GB, dentro del presupuesto de disco. sha256 también en /root/pilot01/model_sha256.txt (CT261).

## 6. Configuración y smoke test CPU
- /opt/ComfyUI/extra_model_paths.yaml: base_path /opt/comfyui-models; carpetas diffusion_models/text_encoders/vae.
- /etc/systemd/system/comfyui.service: usuario dedicado comfyui (uid 999, nologin), ExecStart /opt/ComfyUI/.venv/bin/python main.py --cpu --listen 127.0.0.1 --port 8188, hardening (NoNewPrivileges, ProtectSystem=full, ProtectHome, PrivateTmp, ReadWritePaths output/user/input).
- INCIDENCIA resuelta: primer arranque falló con PermissionError /opt/ComfyUI/temp (faltaba chown del directorio temp al usuario comfyui). Corregido con chown; sin cambios de alcance.
- Smoke (servicio activo): /system_stats 200 → comfyui_version 0.49.0, python 3.13.5, pytorch 2.16.0+cu132, argv ["main.py","--cpu","--listen","127.0.0.1","--port","8188"], device cpu, bind solo 127.0.0.1:8188. Log: "Adding extra search path" para las 3 carpetas del volumen. Nodos Z-Image presentes en /object_info (p. ej. ZImageFunControlnet, TextEncodeZImageOmni, ComfyCloudZImageTurboNode).
- SIN inferencia y sin reclamación de validación GPU, según contrato.
- Servicio detenido tras verificar (autorización expresa adicional del operador): inactive, disabled, puerto 8188 libre. CT261 queda corriendo, idle.

## 7. Estado final de la infraestructura circundante
- Basalt (192.168.0.164:8134): INTACTO y operativo — ping 0% pérdida, /health HTTP 200, modelo qwen4-base loaded, max_context 131072 (verificado tras la parada del servicio).
- GPU, NPM, producción, VM103, CT900, firewall/NAT, configuración/permisos de Hermes: sin tocar.
- MCP proxmox-skynet: usadas solo create_container, get_container(_config), get_next_vmid, get_pool, control_container_power(start/stop), update_container_config(tags). Sin exec ni borrado (no habilitados).

## 8. Rollback disponible (aprobación separada)
- Parar CT261 (MCP control_container_power stop) o dejar idle.
- phpIPAM: DELETE registro id 67 (verificar IP/subnet/identidad antes).
- MikroTik: DELETE /ip/dns/static/*17 (solo por ID).
- Borrado del contenedor 261: el MCP no expone destroy → acción del operador (pct destroy 261 --purge) o dejar detenido. Solo recursos del piloto.

## 9. Lecciones registradas
- Bug PVE #7864: crear CT con tags + pool desde API devuelve 403 VM.Config.Options; workaround: crear sin tags y añadir tags después (update_container_config).
- ComfyUI en LXC unprivileged necesita /opt/ComfyUI/temp con escritura para el usuario del servicio (no solo output/user/input).
- Plantilla Debian 13 en LXC muestra "degraded" por unidades de montaje legacy: cosmético.
- La comprobación ARP debe hacerse sobre el CUARTO octeto del subnet real (192.168.0.x), no sobre el tercero.