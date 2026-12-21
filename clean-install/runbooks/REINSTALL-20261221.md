# SKYNET — reinstalación reproducible y checklist posterior
2026-12-21. La construcción paralela ha alcanzado los seis contenedores. No equivale a aceptación global ni promoción. Este índice evita redescubrir decisiones; conserva el orden y las verificaciones.

## Cómo usar los scripts

Los scripts existentes de Knowledge, Inference y Office se mantienen sin duplicación. Los añadidos en Agent/Media/Chat y Office MCP están reconstruidos de los bloques y salidas de 21/12; se comprobó sintaxis Bash/Python y el hash del system prompt, no se ejecutaron en LAN. No rotularlos literalmente como PASS: los PASS corresponden a los bloques interactivos originales y al estado observado. No ejecutar masivamente en la infraestructura activa. Revisar requisitos, correr una etapa, comprobar salida y guardar resultados. No reset, destroy, clonación del antiguo DB ni reasignación de GPU. Guardar credenciales en KeePass/archivos privados protegidos; Git nunca contiene tokens ni sesiones.

| Orden | CT / IP | Receta y evidencia |
|---|---|---|
| 1 | CT270 .162 | [Knowledge](../containers/knowledge/README.md), scripts de ingestión/QMD y unidad versionados |
| 2 | CT271 .166 | [Office base](../containers/office/README.md), scripts preexistentes; no reutilizar IP histórica .177 sin revisar red |
| 3 | CT272 .161 | [Inference](../containers/inference/README.md) + [K25](../containers/inference/ACCEPTANCE-20261221.md), ventana GPU previa autorización |
| 4 | CT274 .163 | [Agent](../containers/agent/README.md), [Office MCP](../containers/office/OFFICE02-MCP-20261221.md), `install-hermes-mcp.sh` y `register-hermes-mcp.sh`; SFTP según receta, WebApp nativa, HTTP DonSeTch |
| 5 | CT275 .165 | [Media](../containers/media/README.md), LFM CPU, ComfyUI instalado pero reservado |
| 6 | CT276 .164 | [Chat](../containers/chat/README.md), aplicación nativa, optimizaciones, conexiones, Office, Vision Bridge, perfil, branding |

Asegurar dependencias mediante sus puertos y DNS antes de conectar consumidores. Para reponer desde cero sin origen DEV conservar copia offline de los artefactos: modelos GGUF/proyectores, Basalt, binarios uv/DonSeTch, versiones/dependencias congeladas, branding del host, configuración Hermes y skills saneadas y backup privado de credenciales. Hoy siguen dependencias de reproducibilidad en archivos privados de host/SKYDEV. Ejecutar `containers/chat/capture-chat.sh` en la instancia que funciona antes de eliminar/migrar nada; salvar bundle fuera del host (no Git). Falta recuperar literal scripts intermedios que solo estuvieron en chat o historial de shell; no importar historial bruto, puede contener secretos. Preservar export exacto de configuración saneada y, cuando se disponga, añadir scripts originales auditados al repositorio.

## POST-CLEAN — gates (actualizado 22/12/2026)

- [x] [CHAT02](../containers/chat/ACCEPTANCE-20261221.md): NPM/HTTPS, perfil SKYNET con usuario normal, chat, DonSeTch, visión, Office entrega real DOCX/XLSX/PPTX, aislamiento básico y persistencia tras reiniciar Open WebUI. QMD SKIP y limitaciones de calidad documentadas; no certificar todos grants ni contexto.
- [x] [POST-POOL/BOOT/ACL/ACCESS](POST-INFRA-ACCESS-20261221.md): tres pools, protección SKYNET/SKYDEV, onboot SKYNET sí / SKYDEV no, orden, credenciales nuevas independientes, API TLS ambos PVE y lectura NPM/IPAM/MikroTik/Git verificadas. No se ha hecho cold boot ni dado autonomía de aprovisionamiento.
- [x] [ACCESS05](PRIVATE-RECOVERY-20261221.md): copia cifrada de credenciales local, descifrado/verificación y SCP a prxovi1 con SHA256 OK. No backup integral ni restore efectivo.
- [ ] NETWORK01: conciliar DNS split local/resolución A exacta, IP y MAC contra IPAM, seis SKYNET y ocho SKYDEV, ambos hosts. Consolidar /etc/hosts de los 14 CT, mantener entradas PVE/localhost, no sobrescribir bloque SKYDEV ya validado. Probar DNS directo y getent por separado; revisar FQDN efectivos, rutas NPM. prxsky1 A corregido y API FQDN ambos hosts PASS. Gijón y futura LAN LAB diferidos; no publicar inferencia/QMD/MCP.
- [x] Herminio: prueba de lectura funcional desde el propio agente usando skills y credenciales nuevas, ambos PVE, NPM, IPAM, MikroTik, Git, inferencia, QMD status y Office MCP. [Evidencia resumida](POST-INFRA-ACCESS-20261221.md). Origen móvil probable según operador, chat básico aceptado; eficiencia REVIEW.
- [ ] Hermes: comprobar nueva sesión/autoconocimiento y carga/límite MEMORY actualizados (sesión reutilizada todavía dice MEDIA/CHAT no disponibles), notificación push/aprobaciones y auth negativa específica si procede; no repetir auditoría de accesos. Prueba de archivo ausente PASS existente.
- [ ] QMD: fase 1 campaña parcial; 6 documentos/11537 páginas convertidos, 36/35106 pendientes. Índice definitivo 0 docs, 0 vectores, sin colecciones. Verificar progreso antes de otra campaña, corregir rutas/CT/GPU antes de ventana autorizada; posproceso, fuentes, embeddings, consultas negativas y recuperación real en ambos consumidores. No confundir conversión con indexación.
- [ ] Exportar manifiestos package freeze/pins/sha/unit files y configuración saneada por CT, SOUL/MEMORY/skills exactas saneadas, artefactos privados y scripts originales restantes; registrar paths y hash. Chat capture bundle/DB, Office datos, branding y modelos/artefactos fuera del host. No copiar secretos a Git.
- [ ] Arranque: configuración ya aplicada, verificar readiness NAS/bind mounts/GPU exclusiva y arranque controlado, recuperar servicio, no hacer reboot host masivo. PBS no accesible en salida y job deshabilitado: confirmar política backup completo y restore real aislado. Recuperación credenciales no reemplaza backup total.
- [ ] CI-05 promoción humana explícita, CI-06 retirada independiente, comparación/paridad SKYDEV sin romper separación. No borrar CT antiguos.
- Diferir ajuste fino de DonSeTch/visión/Office/compaction, red LAB/IoT, cuotas y renumeración, Gijón, Jarvis. No bloquear la instalación ya construida por mejoras que no sean de aceptación.
