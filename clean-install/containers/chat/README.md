# CHAT01 — Open WebUI clean install (CT276), 2026-12-21

Estado al cierre del 21/12: construcción, integración y branding verificados; [CHAT02 aceptación funcional](ACCEPTANCE-20261221.md) con perfil definitivo/usuario no admin y persistencia tras reinicio del servicio, QMD pendiente por corpus vacío. Calidad y promoción formal pendientes. No confundir la aceptación LAB OW06 del CT257 con la del CT276.

## Inventario y dependencias

CT276 skynet-chat.pika.com.es, 192.168.0.164, MAC BC:24:11:09:E5:1F, Debian 13.6 template, 4 cores, RAM 8192 MiB, swap 2048 MiB, rootfs 32 GiB tank-sata02 y mp1 32 GiB /opt/open-webui-data (backup=1), nesting=1, unprivileged, vmbr0/gw/DNS .254, onboot=1, protección=1, startup order=40,up=15,down=120 (POST-BOOT01). Python 3.12.16 (uv 0.13.13), Open WebUI 0.14.0, Torch 2.15.0+cpu, 249 paquetes observados. Venv /opt/open-webui-venv, data separada. No Docker ni GPU. Unidad open-webui.service root, /etc/open-webui/open-webui.env mode 0600, puerto 8080. AUTH=true, registro habilitado para creación inicial y luego deshabilitar, role pending, Ollama disabled, OpenAI enabled, passthrough disabled. Secret key nueva; Basalt no tiene auth propia (dummy skynet-local, LAN, no publicar). No copiar usuarios, conversaciones, SQLite ni .env de SKYDEV.

| Dependencia | Endpoint | Mecanismo |
|---|---|---|
| Basalt | http://skynet-inference.pika.com.es:8134/v1 | qwen4-base |
| QMD | http://skynet-knowledge.pika.com.es:8181/mcp | MCP nativo, sin auth LAN |
| DonSeTch | http://skynet-agent.pika.com.es:8765/mcp | MCP HTTP nativo, bearer independiente |
| Vision LFM | http://skynet-media.pika.com.es:8080/v1 | modelo exacto /opt/modelos/lfm/LFM2.5-VL-3B-Q4_K_M.gguf |
| Office | http://skynet-office.pika.com.es:8000 | máquina nativa terminal, bearer REST independiente de Hermes |

## Recetas de reconstrucción

Los bloques originales se ejecutaron interactivamente el 21/12. Esta carpeta contiene **reconstrucciones de esas recetas** (sintaxis comprobada localmente, no reejecutadas en Proxmox), no una certificación de los nuevos ficheros como instalador completo. No aplicar sobre CT existente. Si falla, parar y revisar versión/API o backup; no improvisar adaptadores. Revisar rutas y esquemas específicos del paquete 0.14.0 antes de ejecutar etapas de API reconstruidas.

Desde prxsky1 con checkout y como root:
1. Verificar IPAM .164, DNS y CT libre; `./provision-base.sh --apply`; después `./install-runtime.sh --apply`. Instalación nativa fijada; resolución de dependencias transitivas no congelada aún. Comparar freeze del despliegue actual antes de repetir instalación sin SKYDEV.
2. En URL LAN crear admin inicial y deshabilitar nuevos registros; confirmar acceso. No guardar contraseña ni JWT.
3. **Antes de reinstalar la instalación actual**, ejecutar `./capture-chat.sh` (solo lectura, bundle privado 0600 bajo /root/skynet-deployment/chat). Preservar fuera del host. Este bundle contiene perfil, funciones/herramientas y plantillas de conexiones sin sus claves directas; sigue siendo privado, revisar campos extra y contenido antes de exportar. No publicar ni cruzar usuarios/datos. Si captura falla, consultar configuración real por API nativa, no forzar. Alternativa histórica: recuperar componentes exactos de CT257 en lectura y validar hashes; no copiar su base.
4. `python3 configure-chat.py create-profile --bundle /ruta/privada/capture.json --apply`; fijar modelo predeterminado SKYNET por UI nativa. `python3 configure-chat.py optimize --apply`.
5. QMD y DonSeTch operativos; `python3 configure-chat.py mcp --bundle /ruta/privada/capture.json --apply`.
6. Office REST operativo, verificar credencial nueva y separada de MCP. `python3 configure-chat.py machine --bundle /ruta/privada/capture.json --apply`. ID observado ba404685-c08e-4166-91a7-53f02592a516; no asumir que futuros IDs son iguales. Verificar máquina en UI.
7. `python3 configure-chat.py vision --bundle /ruta/privada/capture.json --apply` y luego `python3 configure-chat.py profile --bundle /ruta/privada/capture.json --apply`. Si la forma del endpoint no coincide con la versión instalada, revisar esquema o utilizar UI/API nativa; no alterar SQLite. El perfil reconstruido exige filtro no global, herramienta activa y hashes exactos.
8. `./restore-branding.sh --apply`: reutiliza script original que ya está en host, comprobación de SHA256SUMS y archivos servidos. Ver [branding](../../../research/DEPLOYMENT-OPENWEBUI-BRANDING-20261215.md). Copia off-host del directorio /root/skynet-deployment/branding pendiente.
9. NPM: proxy existente, destino .164:8080 HTTP, conservar TLS, WebSockets y ACL LAN; comprobar dominio real y acceso HTTPS en navegador. No publicar APIs internas. Confirmar hard refresh y splash.
10. Aceptación CI-04, ver checklist central. No promover por health solamente.

## Resultados de la sesión

- CHAT01-A/B/C/D: CT257 inspeccionado solo lectura; CT276 nativo construido, health true, modelo qwen4-base disponible. Primera consulta base funcionó, 9.15 s / 104.1 t/s y herramientas nativas superfluas (6929 tokens de herramientas); no usar como benchmark definitivo.
- F6: DonSeTch 5.7.13 HTTP autenticado en CT274 8765, sin tocar transporte stdio ni gateway; 401 sin token, 200 con token, ambas instancias y navegador activos.
- F7: initialize MCP 2025-03-26 y tools/list desde CT276; nombres servidor web_fetch, web_search, web_crawl, web_screenshot (sin prefijo). Primer script falló por buscar nombre prefijado. Corrección F7B búsqueda pública PostgreSQL: 7/7 resultados, 0.879 s, fuente oficial primera; Exa rate limited, no imputar degradación global. Sin prueba de navegador HTTP autenticado.
- G3: AUTH_ADMIN_OK, MODEL_CREATE_OK, DEFAULT_MODEL_OK, perfil skynet/base qwen4-base persistido.
- G4: export/import nativo y readback: rag.bypass_embedding_and_retrieval true; web.search.enable, chat.tool_search.enable, chat.programmatic_tool_calling.enable, chat.tool_call_labels.enable, code_interpreter.enable, image_generation.enable, video_generation.enable false. Config privada pre-g4. No borrar embeddings ni herramientas de terceros.
- G5: qmd y donsetch URL/FQDN y auth comprobadas por API; no conservar claves SKYDEV, cookies forwarding false, read grants heredados. No confundir registro con uso real.
- G6A/B: Office API OpenAPI 200; REST key rotada (solo /etc/open-terminal/service.env), servicio REST reanudado, MCP PID/env hash intactos. Máquina Skynet Office verify true y persistida. No volver a rotar en una reproducción si ya es nueva; afecta consumidores existentes.
- G7: fuente Vision Bridge exacta validada, LFM endpoint registrado; importación y valves por API. Filtro inicialmente inactivo, tool activo, ambos hashes OK. Upstream Classic298 pin 2dedd037c689887e24ba2916c85dae7292932a72. Filter strip_only true, purge_from_history false, delete_file_record false, tool vision_model_id exacto indicado arriba. No crear un puente propio.
- G8: filtro activo no global; perfil SKYNET, base qwen4-base, tools qmd, donsetch, vision_bridge_tool, filter vision_bridge, máquina Office. Capabilities vision/file_upload/terminal/citations/status_updates/usage/builtin_tools true; web_search, file_context, image_generation, video_generation, code_interpreter, memory false. Builtins todos false excepto visualizations. Prompt exacto de 5215 bytes (sin LF final), SHA256 870786aa0c4d18c39d7e054517e72d523d93fbfebd756cd76875b911d8d255b8: [system-prompt.txt](system-prompt.txt). El artefacto histórico tiene el mismo texto con LF final; no confundir con v2 anterior de 4884 bytes. No reescribir prompt durante reinstalación.
- G9: branding original comprobado y restaurado, cuatro hashes de backup, tres ficheros servidos con hash correcto, servicio active y health true. SKYNET CAPYBARA ONLINE.

## Pendientes expresos

NPM/HTTPS end-to-end, validación natural y usuario no admin comprobados en CHAT02; verificar flags/grants exactos de visibilidad para reproducibilidad y QMD real cuando tenga corpus (modelo + permisos independientes para QMD, DonSeTch, Vision Bridge y Office, sin public write). Context compaction nativa [receta histórica](../../../research/SKY-CONTEXT-CLEAN-INSTALL-20261217.md) pendiente de confirmar en CT276; no copiar de memoria. QMD campaña en curso; resultado vacío no implica fallo de integración. Visión lenta pero funcional en MEDIA/Hermes; no cambiar motor por ahora. Imagen/vídeo generación reservados, ComfyUI parado. Revisar export saneado definitivo, package freeze y test cold restart/restore. No marcar CI-05.
