# SKY-PVE-ACL01 / PIRÓLISIS — auditoría A/B (2026-12-18)
Estado: inventario y decisión de clasificación, sin mutaciones. Fuente: salidas reales operador prxsky1 de pveum acl list, user token permissions, pool list y miembros, role list, cluster/resources, pvesm list y user/token list. Relación [APPROVAL01](SKY-HERMES-APPROVAL01-ANALYSIS-20261218.md) y [DESIGN01](SKYNET-CLEAN-INSTALL-DESIGN01-20261217.md).

## Inventario y decisión operador
| VMID | Nombre | Estado | Pool |
|---|---|---|---|
|100|ovol8vm01|stopped|sin pool|
|102|searxng|running|INFRA-PROD|
|103|w11ov1|running|SKYNET-LAB|
|205|SKYNECITO|running|INFRA-PROD|
|250|llama-cpp|running|INFRA-PROD|
|251|hermes-agent|running|INFRA-PROD|
|252|openwebui|stopped|INFRA-PROD|
|253|vision-lfm|running|sin pool|
|254|ragflow|stopped|sin pool|
|255|haystack|running|sin pool|
|256|tei|running|sin pool|
|257|openwebui-clean|running|sin pool|
|258|codex-agent|running|sin pool|
|259|forage|running|sin pool|
|260|skynet-office|running|sin pool|
|261|comfyui|running|SKYNET-LAB|
|900|hermes-test|stopped|SKYNET-LAB|

Operador confirma VM103 puro laboratorio (pruebas MCP/control remoto; agente Hermes de pruebas) y desea permisos completos de administración de guest para Herminio. Mantener VM103 en SKYNET-LAB; no equivale a autorización de destrucción en una misión concreta ni de acceso global al hipervisor. CT261 y CT900 también miembros; retirada de CT900 no autorizada. ia-lab vacío según inventario previo, no miembro listado en cluster/resources. Los CT sin pool no tienen por ello permisos de escritura concedidos (auditoría global); clasificar antes de modificaciones. Candidato: agrupar explícitamente núcleo activo actual y final bajo INFRA-PROD; no mover máquinas sin ratificar.

## Identidades efectivas
- hermes-adm@pve enable=1, expire=0, token api privsep=0, expire=0. ACL en usuario: / PVEAuditor propagado; /nodes/prxsky1 HermesSyslog (Sys.Audit, Sys.Syslog); /pool/SKYNET-LAB PVEVMAdmin y PVEPoolAdmin; /sdn/zones/localnetwork/vmbr0 HermesSDNUse (SDN.Use); /storage/tank-sata01 y /storage/tank-sata02 PVEDatastoreAdmin. No ACL global mutable.
- PVEAuditor: Datastore.Audit, Mapping.Audit, Pool.Audit, SDN.Audit, Sys.Audit, VM.Audit, VM.GuestAgent.Audit. Efectivos sobre 250, 251, 252, 205, 102 sólo auditoría. 103, 261, 900 tienen VM.Allocate, VM.PowerMgmt, configuración, backup/clone/snapshot/rollback/migrate/replicate, VM.Console, GuestAgent read/write/filesystem/unrestricted, Pool.Allocate heredados del pool. No afirmar que toda operación posible esté expuesta por MCP.
- ia-local@pve (deshabilitado) + token openwebui privsep=1 expire=0: PVEAuditor en / (usuario y token).
- ia-provisioner@pve (deshabilitado) + token openwebui privsep=1 expire=0: IAProvisioner e IAPoolReader en /pool/ia-lab; IANetwork en vmbr0; IATemplateReader en /storage/local, todos en usuario y token. Roles legados IAProvisioner (VM.Allocate, VM.Audit, VM.Config.CPU/Disk/HWType/Memory/Network/Options, VM.PowerMgmt), IAPoolReader (Pool.Audit), IANetwork (SDN.Use), IATemplateReader (Datastore.Audit), IAStorage (Datastore.AllocateSpace, sin ACL visible). Retirada definitiva pendiente de auditoría de consumidores y autorización. No reactivar ni eliminar.

## Almacenamiento y riesgo
- tank-sata01 contiene rootdir VMIDs 102, 250, 251, 259, 900. En particular Basalt y Hermes comparten almacén con laboratorio.
- tank-sata02 contiene rootdir VMIDs 252 (2), 253, 257 (2), 261 (2), imágenes VM103 (2 pequeñas; no asumir que sean todos sus discos).
- PVEDatastoreAdmin concede Datastore.Allocate, Datastore.AllocateSpace, Datastore.AllocateTemplate y Datastore.Audit en ambos. Es excesivo para mero aprovisionamiento y puede afectar la configuración de almacenes compartidos; no se ha probado modificación/desactivación/borrado. Privilegios sobre almacenes no equivalen automáticamente a borrar cualquier volumen de guest protegido: comprobar controles API/ownership. PVEDatastoreUser nativo contiene Datastore.AllocateSpace y Datastore.Audit, candidato para reducir alcance conservando capacidad de aprovisionar; validar con pruebas positivas y negativas, no afirmar ausencia completa de riesgo (capacidad agotable).
- Candidato inmediato: sustituir PVEDatastoreAdmin por PVEDatastoreUser en ambos paths del usuario Hermes, sin modificar VMACL, pool ni almacenamiento físico; añadir rol limitado y retirar amplio con rollback de ACL exacta si se autoriza. Revisar efectivo después y comprobar acceso MCP de lectura; creación nueva sólo si alcance de ensayo aprobado. No mutar ya.
- Diseño futuro: separar almacenes/datasets de lab de núcleo y establecer cuotas/presupuestos; limitar token por privsep=1 y caducidad/rotación/consumidor, no ampliar permisos globales; verificar administración de pools y privilegios mínimos antes de clean install. Reutilizar mecanismo nativo PVE. No asumir que ausencia de destroy en MCP protege frente al uso directo de token.
- Documentación de referencia: https://pve.proxmox.com/pve-docs/pve-admin-guide.pdf (Storage, Volume Ownership, User Management/ACLs). Evidencia exacta de privilegios basada en salida local, no en versión web.

Próximos pasos: operador ratifica reducción de permisos storage o aplazamiento; inventariar quién posee recursos sin pool y resolver legado separadamente. No eliminar CT, pools, usuarios ni roles, no cambiar tokens/ACL sin aprobación. Mantener núcleo operativo.


## PIRÓLISIS05/06 — retirada del legado ejecutada por operador (18/12/2026)
Autorización expresa del operador en sesión, únicamente para artefactos antiguos, sin modificar permisos de hermes-adm@pve, máquinas, storage, infraestructura activa o roles nativos.
- PIRÓLISIS05-A: backup local protegido /root/skynet-backups/pirolisis05-20261218-111448 (user.cfg, ACL/roles/users y permisos Hermes antes/después, chmod 600). Eliminar exactamente 10 ACL: ia-local usuario+token PVEAuditor en /; ia-provisioner usuario+token IAProvisioner e IAPoolReader en /pool/ia-lab, IANetwork en /sdn/zones/localnetwork/vmbr0 e IATemplateReader en /storage/local. Quedan 7 ACL, todas de hermes-adm@pve, idénticas a las iniciales. Diff de permisos efectivos general omitió /pool/ia-lab y /storage/local al desaparecer entradas explícitas; consultas dirigidas --path a ambos confirmaron los siete privilegios PVEAuditor heredados, no pérdida real.
- PIRÓLISIS05-B: pool ia-lab confirmado sin miembros, hermes-gateway/dashboard active, hermes mcp test proxmox-skynet stdio /usr/local/bin/proxmox-mcp conectado en 408ms y 142 herramientas descubiertas (no prueba de llamada PVE autenticada), Open WebUI /health status true, Basalt /health status ok, qwen4-base loaded, max_context 131072. No reinicios.
- PIRÓLISIS06: backup local protegido /root/skynet-backups/pirolisis06-20261218-111719, prechecks pool vacío y ausencia ACL legado. Ejecutados pveum user token remove ia-local@pve openwebui y ia-provisioner@pve openwebui, pveum user delete ambos, pveum role delete IAProvisioner, IAPoolReader, IANetwork, IATemplateReader, IAStorage y pveum pool delete ia-lab. Inventario final operador: usuarios root@pam y hermes-adm@pve; pools INFRA-PROD y SKYNET-LAB; siete ACL de Hermes intactas. Diff textual sólo invirtió orden PVEPoolAdmin/PVEVMAdmin en la misma ruta /pool/SKYNET-LAB, sin cambio semántico. No se destruyeron guests/volúmenes ni se modificaron servicios. Comandos de eliminación completados sin error; listado de roles/token activo posterior a fase06 no mostrado todavía. Validación funcional real de servicios posterior a fase05, no afirmar nuevas pruebas tras fase06.
- Rollback de ACL (fase05, si hiciera falta antes de fase06) mediante pveum acl modify de las 10 entradas exactas a partir de acl-before.txt; después de fase06, recrear sólo identidades/roles/pool necesarios y emitir tokens nuevos (secreto revocado no recuperable con backup user.cfg); no sobrescribir user.cfg completo ni copiar backups a GitHub.
- Legado retirado; no repetir auditoría o limpieza. Mantener VM103 en SKYNET-LAB y siete ACL actuales. La posible reducción PVEDatastoreAdmin, separación de privilegios del token activo, clasificación de guests sin pool, protección intraguest de Hermes y permisos de construcción/promoción se difieren al diseño clean install según [DESIGN01](SKYNET-CLEAN-INSTALL-DESIGN01-20261217.md). No confundir cierre de legado con certificación integral de seguridad.
