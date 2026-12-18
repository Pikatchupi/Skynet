# SKY-HERMES-APPROVAL01 — análisis HA01-A–E
Fecha 2026-12-18. Estado: investigación documentada, sin modificación de Hermes ni de infraestructura. Política candidata, NO autorizada para instalación. Fuente de verdad: GitHub. Antecedentes: [diseño](SKYNET-CLEAN-INSTALL-DESIGN01-20261217.md) y [auditoría CT261](../pilots/sky-media-pilot01/AUDITORIA-ENTREGA-20261218.md).

## 1. Evidencia local
Operador inspeccionó CT251 en solo lectura (pct exec 251 -- bash -ls), Hermes Agent 1.0.5 stable, git e84079c39520fd83a678a41cbeaab2c01dc4c114, instalación /root/.hermes/hermes-agent, Python 3.14.9. No actualizar.
- hermes approvals: suggest (extrae propuestas de allowlist de historial de decisiones humanas), test (simulador).
- hermes approvals test --json -- "<comando>": detector estático real, no ejecuta, no solicita ni persiste decisiones, RC 0 allow / 2 ask-approval / 3 deny. No prueba un veredicto real del LLM smart.
- hermes config get: approvals.mode=smart, approvals.timeout=300, approvals.cron_mode=deny, approvals.single_query_mode=deny, approvals.unattended_mode=deny, auxiliary.approval.provider=auto, auxiliary.approval.model vacío. Proveedor/modelo efectivo y latencia del guardián no verificados.
- --oneshot: ayuda indica bypass de approvals; distinto de hermes chat -q, que usa single_query_mode. --yolo y mode=off omiten las guardas ordinarias, no son solución general; existen pisos de denegación. No usar ambos para conseguir autonomía.
- approval/context.py normaliza manual/smart/off; políticas headless binarias approve/deny; hosted-room policy puede intervenir en modo. hermes_cli/approval_mode.py: /approvals [manual|smart|off] modifica persistentemente perfil, no sesión; no utilizar para autorizar una misión.
- Documentación local: apps/docs/content/en/user-guide/security.md, configuración y features/hooks.md. Allowlist permanente acepta texto exacto, glob o clave de regla, afecta futuras sesiones y también headless; no autorizar stop/restart system service, systemctl, ssh, categorías amplias ni minar/aplicar automáticamente allowlist. Autorización once/session/always de una petición no equivale a alcance de misión. Deny rules y hardline son refuerzos, no ACL del sistema.
- approval/smart.py confirma approvals.smart_policy (default vacío en config_defaults.py), añadido como instrucciones de operador al system prompt del guardián. El guardián recibe comando no confiable (comentarios reconocibles filtrados), descripción y política; no recibe conversación/contrato de misión completo. Respuesta APPROVE/DENY/ESCALATE, temperatura 0, max_tokens=16, configurable modelo auxiliar; vacío/fallo/escalate solicita intervención según contexto. Política por perfil, no prueba de ejecución aislada. No cambiar config activa.
- hooks pre_tool_call puede bloquear o exigir aprobación; pre_approval_request y post_approval_response observadores, no autorizan; on_human_input_request observa bloqueos CLI/gateway (sin ID de respuesta), on_session_prompt en gateway aporta session_id/prompt_id/execution_generation y params redactados, on_session_prompt_settled notifica cierre; documentación advierte que no se abre prompt si no hay viewer. Transporte nativo de plugins para presentación/respuesta humana vinculada a solicitud, no API de autorización por misión. Verificar móvil, gateway/CLI y autenticación en ensayo separado.

## 2. Simulaciones HA01-D, sin ejecutar
| Entrada | Veredicto | Regla | RC |
|---|---|---|---|
| systemctl status comfyui | allow | ninguna | 0 |
| systemctl stop comfyui | ask-approval | stop/restart system service | 2 |
| ssh root@192.168.0.175 systemctl stop comfyui | ask-approval | stop/restart system service | 2 |
| ssh root@192.168.0.164 systemctl stop skynet-inference-ada02 | ask-approval | stop/restart system service | 2 |
| pct stop 250 | allow | ninguna | 0 |

No inferir que CT251 tenga pct, conectividad o permisos reales para detener CT250. Simulador no detecta esa acción; la protección debe ser externa. No confundir resultado dinámico smart con detector estático. El piloto reportó bloqueo/expiración para detener ComfyUI pese a estar dentro del contrato; causa concreta del veredicto/latencia no comprobada.

## 3. Contraste web oficial (18/12/2026)
- https://hermesagent.com/docs/user-guide/configuration#custom-smart-approval-policy confirma approvals.smart_policy, reglas personalizadas al prompt del guardián.
- https://hermesagent.com/docs/user-guide/security confirma modos y políticas headless.
- https://hermesagent.com/docs/reference/slash-commands documenta /approve [session|always].
- https://hermesagent.com/docs/user-guide/features/plugins documenta transportes de aprobación vinculados a petición humana, no autorización por misión.
Web actual contrastada con el código local. No localizada autorización nativa integral por misión en fuentes revisadas, no afirmar inexistencia absoluta.

## 4. Propuesta de diseño (pendiente de aprobación)
Mantener smart y deny headless; evaluar smart_policy para reducir falsos positivos en operaciones rutinarias sobre recursos de laboratorio explícitamente delegados, nunca tratarla como frontera de permisos. No usar comentarios del comando como autorización. No autorizar un rango completo por IP ni reglas globales de servicios. Probar primero sobre recurso desechable y credenciales incapaces de acceder/modificar núcleo: separación de identidad, pool, storage, acceso SSH y firewall; comprobar permisos efectivos Proxmox y exposición de tokens, prohibir elevación, borrado ajeno, autoprotección y modificaciones de ACL. Los cambios de alcance, GPU, publicación, producción o permisos requieren operador. Evitar reutilizar el token actual como barrera suficiente; revisar SKY-PVE-ACL01/PIRÓLISIS antes de delegar clean install.
La skill futura SKY-PROVISION01 debe registrar contrato aprobado (objetivos, recursos exactos, límites y exclusiones), checkpoints durables y pruebas, operar autónomamente dentro de alcance y escalar excepciones. Validar idempotencia. No inventar orquestador ni código de autorización propio por defecto.
SKY-HERMES-NOTIFY01: priorizar cliente oficial y evaluar transporte de sesión existente, probar con caso inocuo y prompt auténtico, móvil cerrado, recepción, respuesta autenticada, misma sesión, caducidad/negativa/desconexión. Los hooks son alternativa para notificar, no sustituyen autorización.
Próxima decisión: definir perfil y alcance de prueba de autonomía con guardián real, sin modificar perfil activo; antes inventariar configuración no secreta del auxiliar de aprobación y permiso externo efectivo. Establecer controles positivos y negativos sin ejecutar acciones contra núcleo. No repetir detector ni alterar políticas hasta autorización.
