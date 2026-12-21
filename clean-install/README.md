# SKYNET — CLEAN INSTALL
Fecha: 2026-12-21. Estado: los seis LXC construidos, CI-04 integración/aceptación y recuperación pendientes; no promoción. [Runbook y checklist POST-CLEAN](runbooks/REINSTALL-20261221.md).
Punto de entrada operativo único para la reconstrucción. El histórico permanece íntegro; no mover ni duplicar experimentos. Ante discrepancia, contrastar última evidencia verificable, no fecha del encabezado ni memoria de chat.

- [Arquitectura y decisiones](ARCHITECTURE.md): seis LXC, dependencias, límites y gates.
- [Preflight](PREFLIGHT.md): inventario de solo lectura y decisiones pendientes.
- [Knowledge](containers/knowledge/README.md): CT270 operativo, campaña documental en curso; QMD LAN, no confundir conversión con indexación.
- [Inferencia](containers/inference/README.md): CT272 [K25 técnico PASS, exactitud REVIEW](containers/inference/ACCEPTANCE-20261221.md).
- [Office](containers/office/README.md): CT271 REST multiusuario y [MCP/SFTP Hermes](containers/office/OFFICE02-MCP-20261221.md), cuatro formatos validados; REST key independiente rotada durante Chat.
- [Agent](containers/agent/README.md): CT274 Hermes 1.0.8, WebApp, MCP, SFTP, comportamiento y DonSeTch HTTP.
- [Media](containers/media/README.md): CT275 LFM CPU operativo y ComfyUI CPU en reserva.
- [Chat](containers/chat/README.md): CT276 Open WebUI 0.14.0 configuración/branding G9 PASS; aceptación end-to-end pendiente.
- [Reinstalación y POST-CLEAN](runbooks/REINSTALL-20261221.md): scripts con orden, prerequisitos y limitaciones; NETWORK01 aplazado, DNS/hosts y recuperación pendientes.

## Control de trabajo
1. Operador + ChatGPT dirigen arquitectura, ratifican decisiones y consolidan documentación; Herminio ejecuta trabajos concretos supervisados, no la reconstrucción genérica.
2. Puertas: CI-00 diseño; CI-01 preflight de capacidad, recursos, acceso y recuperación; CI-02 knowledge primero (instalación aislada, fase 2 bloqueada hasta inferencia autenticada); CI-03 inferencia y resto de servicios; CI-04 integración/seguridad/restore; CI-05 promoción; CI-06 retirada separadamente autorizada.
3. Estados por ficha: documentada / receta revisada / construida / smoke / aceptación / promovida. Nunca confundirlos.
4. LXC nativo Proxmox, sin Docker, versiones reproducibles. Ningún cambio sobre sistema actual, ni parada GPU, ni destrucción sin autorización específica.
5. Cada hito registra resultado, commit, riesgos, siguiente acción y modifica CURRENT_STATE, ROADMAP y PROJECTS cuando corresponda. Nunca publicar credenciales, cookies, datos corporativos o volcados de sesiones. Secretos/artefactos privados se custodian fuera de Git.

Fuentes de gobierno: [AGENTS](../AGENTS.md), [principios](../SKYNET-PRINCIPIOS.md), [guía maestra histórica](../research/SKYNET-CLEAN-INSTALL-MASTER-20261217.md), [diseño histórico](../research/SKYNET-CLEAN-INSTALL-DESIGN01-20261217.md). La presente fase consolida, no reemplaza sus evidencias.
