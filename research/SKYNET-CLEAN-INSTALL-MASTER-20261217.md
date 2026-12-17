# Skynet — guía maestra de instalación limpia
Fecha: 2026-12-17. Prioridad obligatoria. Estado: BORRADOR DE CONTROL Y RECONSTRUCCIÓN; instalación limpia integral aún no ejecutada.
Responsables intercambiables: operador humano o Hermes. GitHub será la fuente de verdad de instrucciones; modelos, corpus, secretos y backups se recuperan desde sus almacenes autorizados.

## 1. Objetivo y reglas
Reconstruir Skynet desde contenedores nuevos, sin copiar entornos experimentales completos ni depender del historial de chat. Inventariar primero la infraestructura real y comparar con GitHub. No reinstalar ni detener producción durante la auditoría. Prueba en entorno aislado y autorización explícita antes de cambios de servicio o uso exclusivo de GPU. No introducir motores, parches ni herramientas nuevas para ocultar defectos. Cada receta debe tener comandos exactos, versiones/commits, configuración sin secretos, dependencias, rutas, checksums, pruebas, logs y rollback. Marcar lo reconstruido pero no probado como tal. No actualizar automáticamente a latest.

## 2. Inventario de partida (contrastar en vivo)
| Nodo/CT | Componente | Evidencia y pendiente |
|---|---|---|
| prxsky1 / 250 | Basalt, Qwen4, DFlash2 | checkpoint CTX128; verificar configuración y modelos |
| prxsky1 / 251 | Hermes, QMD MCP | checkpoint CTX128; exportar skills y configuración saneada, QMD índice y versiones |
| prxsky1 / 253 | Vision Bridge | recuperar receta real y smoke test |
| prxsky1 / 255 | Haystack, MinerU, corpus | runbooks R05; preservar lock y scripts exactos |
| prxsky1 / 256 | TEI | verificar uso, modelo y receta |
| prxsky1 / 257 | Open WebUI | recuperar branding, perfiles, configuración y multiusuario |
| prxsky1 / 259 | Hound/Donsetch | verificar servicio, versión, skill y configuración |
| prxsky1 / 260 | Open Terminal | recuperar ofimática, aislamiento multiusuario |
| prxovi1 / 107,110 | NPM y phpIPAM | dependencia externa; HTTPS y GET autenticado verificados; escritura no probada |
No asumir que todos los CT históricos son necesarios. CT252 y otros recursos: clasificar tras auditoría. Hardware de referencia Ryzen 9 7900, 192 GB RAM, RTX4060Ti 16GB, ZFS NVMe; verificar antes de dimensionar.

## 3. Orden propuesto (validar grafo de dependencias en auditoría)
A. Proxmox, almacenamiento, red, DNS interno, firewall, GPU passthrough/driver y PBS. PBS-BCK2TB observado inaccesible y tarea de backup deshabilitada; verificar copias y restauración antes de intervención destructiva.
B. Inferencia Basalt CT250: modelo y drafter exactos, perfil de expertos, config y unidad systemd. Referencia [CTX128](SKY-HERMES-CTX128-INSTALL-CHECKPOINT-20261216.md). Validar /health, /v1/models, generación y contexto largo. El checkpoint es histórico: contrastar estado posterior; no reproducir ajustes candidatos como aceptados.
C. Servicios de conocimiento, búsqueda y herramientas: QMD, Haystack, TEI, Hound, Vision Bridge, Open Terminal. Determinar cuáles son operativos/experimentales, dependencias reales y modelos; restaurar datos e índices por mecanismos nativos. No sobrescribir índice QMD operativo durante pruebas.
D. Hermes: versión, proveedor, MCP, permisos, skills, memoria autorizada, credenciales nuevas; verificar herramienta real y aislamiento. Compression 128K configurada pero no aceptada: R05 completó, sesión posterior agotó cinco intentos. Registrar y probar aparte; no introducir cambios especulativos. Candidato reasoning budget 16K no demostrado efectivo.
E. Open WebUI: perfiles, conexiones, autenticación, branding, multiusuario. Validar desde cliente.
F. Integraciones externas: GitHub, Proxmox, phpIPAM y otras aprobadas. Crear credenciales fuera de GitHub. phpIPAM: URL https://ipadm.pika.com.es/api/herminio/; token en archivo protegido de Hermes. No publicar secretos. Verificar DNS real sin --resolve, saneamiento de cabeceras proxy y permisos API efectivos; GET 200 verificado con --resolve. No dar por verificada escritura. Auditar permisos antes de reproducir acceso.

## 4. Ingestión documental: fase 2 aceptada funcionalmente, no instalación limpia probada
Fuentes vigentes (corrección R05 commit 71ac0b4):
- [Instalación limpia MinerU](SKY-KNOWLEDGE01-CLEAN-INSTALL-R05-20261216.md)
- [Procedimiento maestro de ingestión](SKY-KNOWLEDGE01-INGESTION-PROCEDURE-R05-20261216.md)
- [STATE R05](SKY-KNOWLEDGE01-HERMES-R05-STATE-20261216.md)
- [Propuesta de skill](SKY-KNOWLEDGE01-SKILL-UPDATE-PROPOSAL-R05-20261216.md)
Entorno uv 0.13.15, Python 3.12.16, MinerU 4.4.6, DocVortex 0.8.9, mineru-vl-utils 2.1.0; lock 115 paquetes en CT255. Recuperar íntegros lock, launcher C04G, audit-volume.py, configuración y llamadas nativas C05; no basta con citar rutas de un CT que se destruirá. Guardar scripts y manifest en GitHub o almacén de artefactos referenciado con hashes. Usar uv nativo y verificar importaciones; no copiar site-packages ni cache contaminada.
Comando de conversión: mineru-kit parse <PDF> --tier advanced --ocr-mode txt --pages all --format zip --output outputs/<doc>.zip. Configuración y entorno según runbook. Posproceso nativo cells y luego titles sobre mismo objeto, roundtrip skip_defaults=True; qwen4-base local. Nunca reinstalar parche title_leveling.py SHA256 65321bd03859803b80583a013f298995ae31a694c0ca43a5db8a72ef19a5982b; original verificado 09ba367f6f8e1ae230e7c4c88ab739809845744d9e6b9b21b5adf95a7c351607.
Corpus experimental: 8 PDF/6552 páginas admitidos por MinerU; 2 fuentes (519 páginas PDF de origen) recuperadas vía HTML oficial, espejo 95 archivos. No confundir admisión con indexación. Conservar originales, artefactos, manifiestos y evidencia 17/17; citación HTML URL+anclaje, no páginas inventadas. Skill skynet-ingestion: aprobación 84fba9ee y versionado definitivo pendientes de confirmación al redactar esta guía. Conservar skill completa y recursos y documentar mecanismo de restauración.
Prueba obligatoria: entregar PDF desconocido a Hermes sin receta adicional y verificar recepción, conversión, auditoría, posproceso, admisión/cuarentena, evidencia y repetición idempotente. Coordinar GPU; no detener inferencia sin autorización. Fase 3: validación QMD aislada con corpus admitido y citas trazables, benchmark frente al índice previo; no iniciada.

## 5. Encargo HERMES-INSTALL01 (siguiente)
Auditoría de solo lectura de GitHub frente a infraestructura real, incluida phpIPAM como contraste (no fuente infalible). Para cada componente producir ficha de instalación desde cero, comandos y versiones exactos, dependencias, configuración exportable saneada, inventario de datos/modelos con rutas y checksums, restauración de skills, credenciales por nombre y cómo provisionarlas (nunca su valor), health/smoke y rollback. Clasificar validado, candidato, histórico, pendiente o bloqueado. Recuperar artefactos faltantes sin exponer claves. Guardar guías y matriz de trazabilidad en GitHub, actualizar esta guía con enlaces verificados y commit. No reinstalar, modificar servicios, redes, QMD ni inventario durante esta auditoría. No repetir benchmarks cerrados. No declarar receta probada si solo se reconstruyó.
Después de aprobación, ejecutar instalación de referencia aislada por etapas, registrar desviaciones y actualizar recetas. Operador humano y Hermes deben poder seguir las mismas instrucciones.

## 6. Puertas de aceptación global
- [ ] Inventario y dependencias contrastados; todas las recetas exactas versionadas.
- [ ] Datos, modelos, lockfiles, scripts, skills y artefactos recuperables; hashes verificados.
- [ ] Backup y restauración comprobados; plan rollback y autorización de ventana.
- [ ] Despliegue aislado desde cero, sin reutilizar venv/caches experimentales.
- [ ] Inferencia y contexto largo; compresión sostenida o limitación aceptada explícitamente.
- [ ] Hermes, herramientas, UI, visión, búsqueda y ofimática funcionales según alcance definitivo.
- [ ] Ingestión autónoma de documento nuevo con gates y procedencia.
- [ ] QMD aislado: recuperación, referencias y regresiones aceptadas antes de promoción.
- [ ] Seguridad, DNS, permisos, persistencia y multiusuario comprobados.
- [ ] Evidencia de ejecución, versiones y commit final; aprobación humana antes de reemplazar producción.

Esta guía es el índice y contrato de reconstrucción, no una receta integral ya ejecutable: las secciones sin comandos verificados son entregables obligatorios de HERMES-INSTALL01.

## 7. Mecanismo de acceso a GitHub desde CT251 (documentado en SKY-IPAM01, 2026-12-17)

Desde diciembre de 2026 Hermes (CT251) tiene acceso directo y permanente al repo `Pikatchupi/Skynet`. No se necesitan `gh`, tokens HTTPS ni saltos por CT255.

Provisioning (repetible en una reconstrucción limpia):

1. Generar clave dedicada sin passphrase: `ssh-keygen -t ed25519 -f ~/.ssh/skynet-github_ed25519 -N "" -C "hermes-ct251-deploy"`.
2. Autorizar en GitHub: repo → Settings → Deploy keys → Add deploy key; pegar la clave pública y marcar "Allow write access". La clave pública NO es secreta; la privada nunca se copia al repo ni a logs.
3. Configurar el alias SSH en `~/.ssh/config`:
   ```
   Host github-skynet
     Hostname github.com
     User git
     IdentityFile ~/.ssh/skynet-github_ed25519
     IdentitiesOnly yes
   ```
4. Repo local: `git clone git@github-skynet:Pikatchupi/Skynet.git /opt/skynet-repo` (o `git remote add origin git@github-skynet:Pikatchupi/Skynet.git` si ya existe).
5. Verificación: `ssh -T git@github-skynet` debe responder "Hi Pikatchupi/Skynet!"; validar pushes con `git push --dry-run` antes del primero real.

Reglas: la clave privada solo vive en `~/.ssh/` del contenedor; rotación = generar nueva, reemplazar la deploy key en GitHub y eliminar la anterior. Permisos efectivos de la deploy key (lectura/escritura) auditados en SKY-IPAM01 con fetch + push --dry-run; la escritura real se ejercita en el primer commit de esa auditoría.
