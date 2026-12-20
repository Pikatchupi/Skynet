# SKY-AUTH01c — Piloto Chromium persistente: informe de instalación y validación

Fecha: 2026-12-20 (UTC) · Estado: **implementación completa; prueba 3 verificada** (reanudada 10:25 UTC con el método validado de la skill `incidencias-pendientes`); pruebas 4–6 (intervalos) pendientes. Presupuesto por turno ampliado 600→1800 s (SKY-HERMES-BUDGET01). Sanearado 20/12/2026 (SKY-AUTH03): dominio de instancia ServiceNow y handle de vault enmascarados; el historial de git NO se reescribe.

## 1. Instalación (verificada)

| Elemento | Valor |
|---|---|
| Usuario dedicado | `sky-browser` (UID 997, sistema, `nologin`, home `/var/lib/sky-browser`) |
| Unidad systemd | `/etc/systemd/system/sky-browser-chromium.service` (activa y habilitada) |
| Proceso Chromium | PID 376990, usuario `sky-browser`, `--headless=new` |
| Perfil dedicado | `/var/lib/sky-browser/chrome-profile` (StateDirectory) |
| CDP | `127.0.0.1:9333` — **loopback only** (verificado con `ss -ltnp`) |
| Sandbox | **Activo** (chrome-sandbox setuid + userns; sin `--no-sandbox` en cmdline) |
| DonSeTch | `donsetch-chromium.service` (9222) **intacta, no modificada** |
| Hermes / browser-harness | **Sin actualizar** |
| Backup config | `/root/.hermes/config.yaml.bak-SKY-AUTH01c-20261220` (sha256 idéntico al original: `d5330509…0c2d`) |
| Config aplicada | `hermes config set browser.cdp_url "http://127.0.0.1:9333"` (línea 688, bajo `browser:`; lectura confirmada con `hermes config get`). El parche directo del fichero fue bloqueado por el guardián de config de Hermes → usada la CLI nativa. |

## 2. Pruebas

### Prueba 1 — Conexión nativa Hermes→Chromium: ✅ VERIFICADA
- Log `agent.log`: `Resolved CDP endpoint http://127.0.0.1:9333 -> ws://127.0.0.1:9333/devtools/browser/3d6a43f3-…`
- Conexiones ESTABLISHED: gateway hermes (PID 96852) y nuevo daemon harness (PID 378039) → `127.0.0.1:9333` (chromium 376990).
- **Sin reinicio de gateway**: la config se recarga en vivo (caché por firma de fichero).
- `browser_exec` operó el navegador persistente (about:blank inicial de la unidad).

### Prueba 2 — Autenticación ServiceNow vía vault: ✅ VERIFICADA
- Navegación a `[INSTANCIA-SN]` (dominio corporativo enmascarado bajo SKY-AUTH03) → redirect a login (perfil dedicado nuevo).
- `browser_vault` (handle `vault_[OCULTO]`): 2 campos rellenados, submit → `/now/nav/ui/home` «Inicio | ServiceNow».
- Duración wall login+consulta inicial: ~37 s. **Una única autenticación**, sin encadenar.

### Prueba 3 — Consulta de incidencias: ✅ VERIFICADA (reanudada 10:25 UTC)
- Método validado (skill `incidencias-pendientes`): **URL directa** `incident_list.do?sysparm_query=…` (plantilla "sin asignar" acotada a mis grupos), NO el wrapper `classic/params/target` (éste no renderiza en la UI Next Experience; la skill manda URLs directas).
- Sesión válida ~30 min después del login, **sin redirect a login y sin re-autenticar** (cookie persiste en el perfil dedicado).
- Breadcrumb coincide con la plantilla: «Estado en (Nuevo, En curso, En espera) > Grupo de asignación es (CGSI_N1_INVENTARIO APLICACIONES, CGSI_N2_RECEPCION DE APLICACIONES, CGSI_N2_BBDD, …)».
- Resultado: **1 registro — INC0751882** (2 - Alta, Nuevo, CGSI_N2_APLICACIONES, asignado vacío) = ancla previa. Duración 1,0 s; 1 llamada `browser_exec`.

### Pruebas 4–6 — Intervalos (30 s / 3 min / 6 min), continuidad y métricas: ⏳ PENDIENTES
No ejecutadas (presupuesto de ejecución agotado). La continuidad del proceso Chromium quedó verificada indirectamente (PID 376990 estable durante toda la sesión, `Restart=on-failure` sin reinicios).

## 3. Rollback (documentado, probado conceptualmente)

```bash
# 1. Parar y deshabilitar el servicio
systemctl disable --now sky-browser-chromium.service
# 2. Eliminar la unidad
rm /etc/systemd/system/sky-browser-chromium.service && systemctl daemon-reload
# 3. Restaurar config de Hermes
cp /root/.hermes/config.yaml.bak-SKY-AUTH01c-20261220 /root/.hermes/config.yaml
# 4. Eliminar usuario y datos (opcional)
userdel -r sky-browser
```
Tras el paso 3, Hermes vuelve a lanzar/receptar su navegador efímero con `inactivity_timeout: 120` (comportamiento previo). DonSeTch nunca se vio afectado.

## 4. Pendientes para cerrar el piloto
1. ~~Ajustar navegación de la consulta~~ **Resuelto 10:25 UTC**: URL directa `incident_list.do` (método validado skill) — prueba 3 ✅.
2. Ejecutar pruebas 4–6: repeticiones con intervalos 30 s / 3 min / 6 min en turnos distintos; medir tiempos y nº de llamadas; verificar continuidad de proceso y sesión (caducidad natural del portal, sin keep-alive).
3. Instalación + rollback + cambio de presupuesto documentados en `research/SKYNET-CLEAN-INSTALL-MASTER-20261217.md` (20/12/2026); cerrar con los resultados completos de pruebas 4–6.
4. Decisión final: mantener `browser.cdp_url` (piloto) o rollback.

## 5. Cambio de presupuesto (SKY-HERMES-BUDGET01, 20/12/2026)
`agent.run_budget_seconds: 600 → 1800` aplicado con CLI nativa; backup `config.yaml.bak-BUDGET01-20261220` (sha256 idéntico previo); verificado con `hermes config get` = 1800 (única línea 1462 del diff). Resto de límites sin cambios: `max_turns: 50`, guardrails 2/3/2→3/5/3, compresión 0.50/0.20, timeouts implícitos del proveedor, contexto motor 131072, reasoning_budget 16384.