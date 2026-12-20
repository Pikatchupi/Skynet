# SKYNET — CLEAN INSTALL
Fecha: 2026-12-20. Estado: CI-00, diseño y consolidación; NO desplegado ni autorización de ejecución. Baseline documental: a6bb8471cb3cec6af6702949573c408f22df0d81 (523 archivos, 207 Markdown).
Punto de entrada operativo único para la reconstrucción. El histórico permanece íntegro; no mover ni duplicar experimentos. Ante discrepancia, contrastar última evidencia verificable, no fecha del encabezado ni memoria de chat.

- [Arquitectura y decisiones](ARCHITECTURE.md): seis LXC, dependencias, límites y gates.
- [Preflight](PREFLIGHT.md): inventario de solo lectura y decisiones pendientes.
- [Knowledge](containers/knowledge/README.md): primera construcción solicitada por operador 20/12; preflight y aprovisionamiento pendiente, sin intervención GPU. Token y DNS obligatorios desde principio.
- [Inferencia](containers/inference/README.md): receta ADA02, construcción posterior; la fase 2 Knowledge requiere ruta Basalt autenticada.
- [Office](containers/office/README.md): baseline OW05 recuperada; construcción paralela siguiente, preflight vivo pendiente, sin GPU ni cambios CT260.
- Fichas futuras: containers/agent/, containers/media/, containers/chat/. Cada una tendrá README único, manifest/versiones, archivos de configuración saneados y pruebas cuando sean necesarios; reutilizar artefactos históricos por enlace.
- Posteriormente: runbooks/ para modos GPU, red, backup/restore, promoción y rollback; evidence/ solo resultados saneados, fechados y vinculados a configuración/commit. No crear directorios vacíos ni scripts sin necesidad.

## Control de trabajo
1. Operador + ChatGPT dirigen arquitectura, ratifican decisiones y consolidan documentación; Herminio ejecuta trabajos concretos supervisados, no la reconstrucción genérica.
2. Puertas: CI-00 diseño; CI-01 preflight de capacidad, recursos, acceso y recuperación; CI-02 knowledge primero (instalación aislada, fase 2 bloqueada hasta inferencia autenticada); CI-03 inferencia y resto de servicios; CI-04 integración/seguridad/restore; CI-05 promoción; CI-06 retirada separadamente autorizada.
3. Estados por ficha: documentada / receta revisada / construida / smoke / aceptación / promovida. Nunca confundirlos.
4. LXC nativo Proxmox, sin Docker, versiones reproducibles. Ningún cambio sobre sistema actual, ni parada GPU, ni destrucción sin autorización específica.
5. Cada hito registra resultado, commit, riesgos, siguiente acción y modifica CURRENT_STATE, ROADMAP y PROJECTS cuando corresponda. Nunca publicar credenciales, cookies, datos corporativos o volcados de sesiones. Secretos/artefactos privados se custodian fuera de Git.

Fuentes de gobierno: [AGENTS](../AGENTS.md), [principios](../SKYNET-PRINCIPIOS.md), [guía maestra histórica](../research/SKYNET-CLEAN-INSTALL-MASTER-20261217.md), [diseño histórico](../research/SKYNET-CLEAN-INSTALL-DESIGN01-20261217.md). La presente fase consolida, no reemplaza sus evidencias.
