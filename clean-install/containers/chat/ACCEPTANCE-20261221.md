# CHAT02 — aceptación funcional CT276, 21/12/2026

Resultado de la sesión: 14/15 comprobaciones funcionales reportadas PASS, QMD pendiente por corpus vacío. No certifica exactitud general, tiempos de producción, seguridad frente a usuarios hostiles ni aceptación global CI-04/05. Salidas de shell y pruebas realizadas por operador; no reenviamos chat privado completo a Git.

## Preflight y batería de API
- Desde CT276 health Chat, Inference, Media y OpenAPI Office HTTP 200 (0.01–0.02s); esquema nativo /api/chat/completions, /api/chat/completed, /api/v1/chats/new, files y auth.
- Script /root/skynet-deployment/chat/acceptance/acceptance-chat.py, evidencias /root/skynet-deployment/chat/acceptance/20261221-203623. T02 autenticación admin PASS; modelos skynet, qwen4-base, LFM.
- T03 respuesta 391 correcta, sin tool_calls, 0.60s, 1084 prompt/25 completion/21 reasoning. T05 DonSeTch y T07 vision devuelven tool_calls correctas sin ejecución por la llamada directa API; REVIEW, no marcar ejecución end-to-end. T06 SKIP QMD. Stream también terminó con tool_calls/[DONE]. No desarrollar un loop propio para sustituir orquestación nativa solo para cerrar esta prueba. Aceptación real por navegador.
- QMD CT270 status con usuario y entorno real: /var/lib/skynet/knowledge/qmd/index.sqlite ~220 KB, 0 documentos, 0 vectores, sin colecciones. Servicio MCP activo no implica datos. Conversión fase 1 separada de indexación.

## UI real
NPM ia.pika.com.es redirigido a CT276 .164:8080, branding y conexión HTTPS confirmados en navegador. SKYNET inicialmente ausente en usuario normal (perfil privado, quedaba qwen4-base sin perfil); corregido para compartir SKYNET público/default y ocultar motores base como diseño. Acceso normal a SKYNET demostrado; flags exactos de visibilidad y grants individuales pendientes de readback de configuración si se usa como receta. No exponer APIs internas. SKYDEV Chat .174 tuvo model not found; no reparar durante consolidación SKYNET.

| Caso | Resultado de uso | Limitación |
|---|---|---|
| Inferencia / chat | PASS funcional en UI, motor qwen4-base central | K25 exactitud 8K REVIEW independiente |
| DonSeTch | Consulta política versiones PostgreSQL, fuente oficial recuperada, respuesta, 13.80s; 5 fetch (4 éxito, una combinación toc/focus rechazada y corregida), una comprobación tiempo | Reducir futuras llamadas a índice/sección cuando proceda; no optimizar ahora |
| Visión | Imagen de prueba Pikachu, 58.77s (LFM CPU 48.63s), 1408x768, respuesta final | Dos intentos analyze_image fallaron al estar fichero en Office; ls/file y analyze_terminal_image funcionaron. Revisar routing, evitar intentos repetidos y latencia; no cambiar motor probado |
| Office DOCX | Word descargado y luego aportado por operador; 2 páginas, tabla 10 versiones, 5 columnas, fuente indicada; python-docx 1.2.0; 35.83s, tráfico web + Office | display_file inicialmente displayed:false; distinguir generación de entrega, conservar verificación real |
| Office XLSX | Descarga/reapertura, 3 hojas, 10 versiones, fechas tipadas, filtros A1:E11, formato condicional A2:E11, gráfico nativo | Gráfico mejorable, fidelidad visual no validada |
| Office PPTX | Descarga/reapertura, 4 slides | Error semántico años EOL ("3–9" vs 1–4), afirmaciones regulatorias necesitan evidencia; fidelidad visual pendiente |
| Office usuario normal | UID no-root 1004, home individual 2770, archivos propios | No prueba adversarial. Respuesta del agente dijo 700, evidencia 2770 |
| Office aislamiento | ls del home admin denegado (exit2); no se abrió contenido privado | Cuidar RC del comando vs echo/RC exterior; no afirmar aislamiento absoluto |
| Persistencia | reinicio solo open-webui.service CT276, active, health true tras ~8s; misma sesión, misma conversación, home y 3 binarios persistieron, prueba web+Office 13.72s | No cold reboot del CT/host; conversación nueva y QMD completo pendientes |

Los tiempos son muestras observadas, no benchmark. No reejecutar batería completa sin cambios. Mantener pruebas de exactitud y calidad separadas de conectividad y generación de archivos.

## Mejoras diferidas
- DonSeTch reducir fetch redundantes, comprobar evidencia/citas; evaluar solo si no empeora exactitud.
- Vision Bridge: separar origen de adjunto y ruta nativa terminal; límite de razonamiento y tamaño de imagen según evidencia, CPU lento, no GPU ni cambios de LFM ahora.
- Office: verificar estructura, cálculos, fechas y render antes de entregar; usar dependencias actuales, no reinstalar por rutina. Comprobar display_file y disponibilidad desde usuario real.
- Open WebUI reinicio carga all-MiniLM-L6-v2 y consulta HF aun con RAG local bypass, prefetch 0 tool servers/1 terminal. No quitar librerías por tamaño; estudiar arranque offline, tool prefetch, compactación nativa/contexto y costes solo tras prioridad del operador.
- QMD: fase 1 de documentos todavía parcial, embeddings/colecciones/validación fuente pendientes. Al completar, prueba recuperación en Chat y Hermes, positiva y negativa con documentación real. No volver a montar RAG alternativo.
- Guardar scripts originales exactos/evidencias saneadas cuando disponibles. Chat capture, snapshot/backup DB y prueba restore aún pendientes; ver [recuperación](../../runbooks/PRIVATE-RECOVERY-20261221.md).
