# SKY-HERMES-NOTIFY01 — Cliente móvil y notificaciones (2026-12-18)
Estado: en curso, antes de actualizar. Relacionado con SKY-HERMES-APPROVAL01 y clean install.
Checkpoint inicial: 2d02929abf1bf436dcb170c5db97431e1284902b.

## N01-A — Auditoría observada
- CT251 hermes-agent: Debian LXC no privilegiado, 4 cores, RAM 8192 MiB, swap 2048 MiB, nesting=1, onboot=1; IP 192.168.0.165; rootfs ZFS tank-sata01 32G, sin montajes adicionales en pct config. Espacio libre 19G.
- Hermes v1.0.5, canal stable, instalación git, HEAD e84079c39520fd83a678a41cbeaab2c01dc4c114, árbol limpio, checkout sin rama visible. Python 3.14.9, SDK OpenAI 2.54.0.
- hermes-mobile-app-connector habilitado, v2.0.3, catalog:official@b9edfe2e. No se ha probado aún el emparejamiento ni entrega push. DonSeTch habilitado 5.7.13 git pinned@a4bad421; hermes-verifier deshabilitado 0.4.1.
- Gateway y dashboard activos y habilitados, escuchan en 0.0.0.0:9120 y 0.0.0.0:9119 respectivamente, procesos distintos. Basalt health OK, loaded, 131072, qwen4-base.
- Objetivos: cliente oficial Android, HTTPS/NPM con LAN/VPN sin nueva publicación WAN, autenticación, privacidad de push, notificaciones de entrega y aprobación/denegación en sesión original; no asumir que funciona entre CLI y gateway. No desactivar guardas ni cambiar ACL PVE, Basalt u otros servicios.

## N01-B — Rollback
Operador ejecutó apagado CT251, snapshot `pre-hermes-106` (2026-12-18 11:41:41 CET), arranque y listado: snapshot presente, hijo de pre-hermes-1. Gateway y dashboard vuelven a figurar en plan. Operador prefiere snapshot PVE sin backup ZIP adicional en esta prueba; no equivale a copia independiente ni exportación para clean install. Mantener snapshot durante validaciones. No se ha probado rollback.

## N01-C — Preparación
`hermes update --check` selecciona stable v1.0.7 (364f6582025d), no v1.0.6. `hermes update --plan`: git v1.0.5, perfiles default/research, restart de gateway/default y dashboard/default por systemd, drain-first si soportado. No actualizar ambos perfiles por separado: comparten codebase.
Release oficial v1.0.7 https://github.com/NousResearch/hermes-agent/releases/tag/v1.0.7 (364f6582025d4c9c85690e1030924699f175b02d): 148 PR, 398 commits no merge, 925 archivos según notas oficiales; notas completas diferidas a 1.1.0. v1.0.6 corrigió push en relay de Hermes Cloud; no implica que CT251 tuviera ese fallo. No afirmar revisión exhaustiva. La actualización aún no se ha ejecutado. Candidato estable v1.0.7, no main/canary, validar servicios, perfiles, modelo, plugins y prueba móvil antes de aceptar.


### N01-C — Actualización ejecutada por operador
Ejecutado `pct exec 251 -- bash -lc 'hermes update --channel stable --no-backup'`. Actualizador seleccionó v1.0.7 (364f6582025d), checkout detached @364f658202; dependencias Python, TUI, web UI y renderer Webapp compilados correctamente. Gateway drenado/pausado durante actualización y reiniciado; instalador actualizó unidad systemd gateway; dashboard reiniciado. Fleet check default pid 1740 @364f6582, up to date. Configuración reportada al día; un skill modificado por usuario preservado, perfil research excluido de sincronización de skills (--no-skills). Catálogo de modelos refrescado. Avisos: fetch historial de tags expiró a 30s (etiqueta de versión puede estar desactualizada; verificar SHA); dashboard systemd sin RestartPreventExitStatus=78 (no modificar todavía). El instalador detectó backend antiguo dashboard puerto 9119, informa que chats de navegador/móvil ya se ejecutan en gateway y dashboard actúa de intermediario; propone dry-run `hermes -p default gateway migrate --backends`, no ejecutado todavía. El cambio de arquitectura requiere inspección y autorización: no confundir Webapp servida por gateway con páginas administrativas dashboard, preservar consumidores y autenticación. No se ha comprobado aún estado real de integraciones ni aprobación de sesión CLI/móvil. Snapshot pre-hermes-106 conservado.
