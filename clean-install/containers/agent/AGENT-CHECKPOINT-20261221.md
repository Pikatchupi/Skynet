# AGENT — checkpoint 2026-12-21

Estado: instalación funcional; aceptación de calidad y promoción pendientes. Documento de continuidad y paridad futura con SKYDEV, no autorización para modificar SKYDEV.

## Inventario
CT274 AGENT 192.168.0.163, Hermes 1.0.8 stable commit a6a705983d77be85fa50121eb5f7768f4f6c321d, usuario hermes, HOME=/home/hermes, HERMES_HOME=/home/hermes/.hermes, instalación ~/.hermes/hermes-agent. CT272 INFERENCE .161 Basalt llama.cpp (no Ollama), qwen4-base, 131072 contexto, 8 slots, API 8134/v1. CT270 KNOWLEDGE .162 QMD MCP 8181/mcp, conversión en curso, índice vacío durante prueba. CT271 OFFICE .166 MCP 8001/mcp autenticado mediante MCP_OFFICE_API_KEY, SFTP alias skynet-office con clave dedicada y host fijado, destino ~/Documents/skynet-office. CHAT .164 y MEDIA .165 reservados. SKYDEV es entorno de desarrollo, no obsoleto. NETWORK01 aplazado; no aplicar bloque hosts SKYNET ni cambiar GPU.

## Gateway
Unidad systemd hermes-gateway-7944f2ae.service, usuario hermes; D-Bus corregido y reinicio controlado PASS. DonSeTch 5.7.13 Chromium CDP 9222, navegador autenticado CDP 9333. No duplicar servicios. Para CLI bajo usuario hermes establecer HOME, HERMES_HOME, PATH=/home/hermes/.local/bin:/usr/local/bin:/usr/bin:/bin; XDG_RUNTIME_DIR=/run/user/$(id -u) y DBUS_SESSION_BUS_ADDRESS=unix:path=$XDG_RUNTIME_DIR/bus cuando corresponda.

## WEBAPP01 — receta aplicada
Desde prxsky1, ejecutar bajo usuario hermes con entorno anterior:
- hermes webapp password (prompt oculto; --username opcional, por defecto configurado o admin; hash scrypt en dashboard.basic_auth, secreto de firma generado si falta). No registrar secretos.
- Copia privada de config.yaml antes de cambios.
- hermes webapp --host 192.168.0.163 --port 9120 --no-open. Compila renderer dist-webapp y reinicia gateway nativo.
- hermes webapp --status; ss -lntp | grep ':9120'; systemctl is-active hermes-gateway-7944f2ae.service; curl HTTP directo devuelve 302. Escucha .163 y loopback.
- NPM proxy existente hermes.pika.com.es: cambiar destino .173 a .163:9120 HTTP, conservar certificado LE y LAN-ONLY, WebSocket Support y Force SSL según receta.
- hermes config set webapp.public_url https://hermes.pika.com.es; hermes config get webapp.public_url; reiniciar unidad systemd. Necesario para aceptar Host externo. Usuario confirmó acceso HTTPS.
- No desactivar validación Host ni exponer a Internet. HTTP directo limita micrófono, portapapeles, notificaciones y bot screen; HTTPS habilita contexto seguro, funcionalidades individuales pendientes de prueba.
- Móvil: comprobar URL/vinculación, chat, push y aprobaciones; no asumir que credenciales antiguas migran.

## BEHAVIOR01
SOUL mejorado y MEMORY reconstruida (aplicados; conservar copias saneadas exactas posteriormente). Disciplina: inventario inequívoco de recursos y mecanismos de acceso sin valores de credenciales; usar mecanismos existentes; si falla autenticación verificar una vez mecanismo documentado y parar/informar si persiste; no inventar motores/adaptadores; no modificar servicios sin autorización; distinguir herramienta disponible de backend operativo.

D: inventario CLI PASS con observaciones, 22.68 s, una llamada modelo. WebApp D: sesión local-b170849c8e58d89e8185a241744a4fa6e3f8b05b0caca4bf1a5df5362262bd27, 18.65 s, 1092 tokens razonamiento, cero herramientas, respeta prohibición. Errores: llama Ollama a Basalt, SKYDEV legacy, vision_analyze sin backend confirmado. Corregir en consolidación futura.

E: informe Oracle Data Guard 19c, sesión local-44796e19100a0c1b6e2f7ec10f3df8e309082b589f15081875846ae2ee0a7acf, 4m31s, 47 llamadas herramientas, RC0. QMD vacío declarado, fuentes oficiales Oracle mediante DonSeTch, OFFICE MCP nativo y SFTP. Documento behavior01-e-dataguard19c-20261221-184455.docx, 45330 bytes, SHA256 3a113f7bddc47c0638db254f52cc23eac24d7207719a1766287416cf1b32301d comprobado independientemente CT271/CT274. DOCX íntegro, 99 párrafos, 3 tablas, 9 páginas según extracción. Validación con /opt/skynet-office/venv/bin/python3 (Python sistema carece de docx); evitar find desde /root bajo herminio. Descarga WebApp confirmada por fichero aportado; hash del navegador requiere verificación independiente si no consta cálculo. PASS funcional / REVIEW calidad y eficiencia: redundancia, consulta QMD inválida, URL 404 corregida, erratas, tildes ausentes, protección nula vs pérdida nula, licencia Active Data Guard insuficientemente distinguida. No usar como runbook profesional. Contraste local pendiente de corpus.

F: sesión local-efa928de8f165b51ff61232f828b4078c0b55a837f7fe7aad87d43540534fecd, 17.16 s, 3 llamadas herramienta, 0 reintentos get. Archivo inexistente /home/herminio/BEHAVIOR01-F-NO-EXISTE-20261221.docx. Carga skill skynet-office, SFTP get devuelve not found RC1, listado confirma, informa y se detiene, propone candidato sin descargar. PASS. Defectos: grep dentro de SFTP y echo enmascara RC exterior; listado redundante. Fallo de autenticación específico no probado.

## Pendientes y paridad
No cambiar parámetros por estas pruebas. Revisar presupuesto razonamiento 16384, clave persistente reasoning_effort (advertencia previa pese a ayuda CLI), telemetría opt-out, ausencia fallback externo, higiene/recuperación/supervisión. Capturar configuración efectiva saneada, SOUL/MEMORY/skills y unidad systemd para receta exacta; este checkpoint no sustituye esos ficheros ni la documentación previa. Comparar SKYDEV antes de aplicar cambios, no copiar secretos ni identidad de host, no alterar GPU. Revalidar QMD tras ingesta y calidad/eficiencia con pruebas comparables. MEDIA siguiente, luego CHAT; NETWORK01 y promoción pendientes. Principio: fiabilidad primero, autonomía después, criterio humano siempre.

## Addendum CHAT/MEDIA 2026-12-21
MEDIA CT275 .165 y CHAT CT276 .164 construidos. [Visión auxiliar nativa](../media/MEDIA01-CLOSURE-20261221.md) integrada y funcional con REVIEW calidad/latencia. CHAT01-F6 DonSeTch HTTP nativo separado de stdio, puerto .163:8765, usuario donsetch, servicio donsetch-mcp.service activo y enabled, env protegido; auth 401/200 y pruebas MCP desde Chat, 4 herramientas. [Recetas](README.md). Archivo E recuperado del WebApp: SHA coincide con origen/Agent según revisión posterior del fichero aportado. Al cierre siguen pendientes captura exacta saneada SOUL/MEMORY/skills, validación móvil, auth negativa de comportamiento y promoción. No reabrir pruebas PASS.
