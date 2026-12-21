# AGENT CT274 — 2026-12-21

- [Instalación y comportamiento](AGENT-CHECKPOINT-20261221.md) — Hermes 1.0.8 pin a6a705983d77be85fa50121eb5f7768f4f6c321d, usuario hermes, gateway systemd, Basalt/QMD/OFFICE/MCP/SFTP.
- [WebApp nativa](configure-webapp.sh): reconstrucción comandos WEBAPP01, password oculto, public_url y gate 302. Login real HTTPS previo confirmado, no probar restableciendo contraseña en instancia activa.
- [Visión nativa](configure-vision.sh): comandos ejecutados MEDIA01-F, endpoint FQDN y reinicio; foto real prueba funcional PASS, calidad/latencia REVIEW.
- [DonSeTch MCP HTTP](install-donsetch-http.sh): CHAT01-F6 reproducible por instalación dedicada sin duplicar Chromium ni alterar stdio. DonSeTch 5.7.13, binario /opt/donsetch/v5.7.13/donsetch. Usuario donsetch, home /var/lib/donsetch-http, unidad donsetch-mcp.service, env root 0600 /etc/donsetch/mcp.env; bearer aleatorio 64 hex, timeout300, bind .163:8765. No poner token en Git. 401/200 y coexistencia confirmados en ejecución original; búsqueda MCP nativa desde CT276 F7B validada. Uso CDP autenticado desde servicio HTTP no demostrado.
- [Office MCP](../office/OFFICE02-MCP-20261221.md): transferencia de variable por stdin y alias SFTP; no reutilizar REST key rotada para Chat.
- [Contexto](../../../research/SKY-CONTEXT-CLEAN-INSTALL-20261217.md): referencia histórica, verificar efectivo en 1.0.8 antes de modificar. SOUL/MEMORY precisos del CT274 y skills todavía deben exportarse y sanearse; los artefactos históricos no equivalen a revisión actual. No versionar memoria personal, cookies, tokens, claves, sesiones ni backup completo.

Los scripts añadidos son reconstrucciones syntax-check, no se han reejecutado en el CT. No alteran SKYDEV; validar existencia y usuario/unidad real antes de ejecutar. Instalación desde cero de Hermes sigue requiriendo capturar los bloques AGENT01 originales y snapshot saneado efectivo. No repetir pruebas de comportamiento ya superadas sin cambio relevante.
