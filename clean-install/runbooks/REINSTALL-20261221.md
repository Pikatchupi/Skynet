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

## POST-CLEAN — gates
- [ ] NETWORK01: retomar solo tras autorización. DNS split local/resolución A exacta, IP y MAC contra IPAM, seis SKYNET y ocho SKYDEV. Consolidar /etc/hosts de los 14 CT, mantener entradas PVE/localhost, no sobrescribir bloque SKYDEV ya validado. Probar DNS directo y getent por separado; revisar FQDN efectivos, rutas NPM y VPN entre sedes. No publicar inferencia/QMD/MCP ni levantar bloque SKYNET automáticamente.
- [ ] Chat NPM/HTTPS y sesión real, base sin herramientas innecesarias, DonSeTch oficial, QMD si corpus indexado, visión, Office entrega real, permisos efectivos usuario no admin. Login/sign-up, tool access, model access y máquinas.
- [ ] Hermes móvil volver a vincular si procede, chat, notificaciones push/aprobaciones; distinguir autenticación del gateway y sesión personal. Validar gestión de fallo de auth específico; prueba de archivo ausente PASS existente.
- [ ] QMD: revisar campaña y validar fuentes, estado de índice, consultas negativas y recuperación real. No confundir conversión con indexación. Quality review inferencia y visión, eficiencia de agente, context compaction pendiente confirmar Chat; no volver a benchmark completo sin cambio.
- [ ] Exportar manifiestos (package freeze, pins/sha, unit files y configuración saneada por CT), SOUL/MEMORY/skills sin información personal, artefactos privados y scripts originales restantes; registrar paths y hash.
- [ ] Decidir onboot/orden tras plan de GPU, verificar arranque controlado uno por uno, recuperar servicio, no hacer reboot host masivo. PBS actualmente no accesible en salida (apagado programado), confirmar política backup y restore real: datos/credenciales privados en backup, modelos fuera según plan, invocación aislada, rollback NPM. Backup off-host de branding/artefactos.
- [ ] CI-05 promoción humana explícita, CI-06 retirada independiente, comparación/paridad SKYDEV sin romper separación. No borrar CT antiguos.
