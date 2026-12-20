# CI-01 — Preflight, solo lectura
Estado: pendiente de ejecutar por operador. No genera archivos, modifica servicios, detiene nada, enciende PBS ni toca ACL. Ejecutar en prxsky1 como root; revisar salida antes de compartir, no entregar credenciales ni configuraciones completas.

```bash
(
echo '===== HOST / VERSION ====='
hostname
pveversion
lscpu | grep -E '^CPU\(s\):|^Model name:|^Thread\(s\) per core:|^Core\(s\) per socket:'
free -h
cat /proc/pressure/memory
echo '===== INVENTARIO PVE ====='
pct list
qm list
echo '===== STORAGE ====='
zpool list
zpool status -x
zfs list -o name,used,avail,refer,mountpoint
timeout 15 pvesm status || true
echo '===== GPU ====='
nvidia-smi
echo '===== CT250 / CT257 ====='
for CT in 250 257; do
  echo "--- CT $CT ---"
  pct status "$CT" || continue
  pct config "$CT" | grep -E '^(hostname|cores|memory|swap|rootfs|mp[0-9]+|dev[0-9]+|onboot|unprivileged|ostype|net[0-9]+):' || true
done
echo '===== INFERENCIA EFECTIVA ====='
pct exec 250 -- sh -c 'systemctl is-active skynet-inference-ada02.service; systemctl is-enabled skynet-inference-ada02.service; systemctl is-active skynet-inference.service; curl -fsS --max-time 5 http://127.0.0.1:8134/health; echo; free -h; df -h / /mnt/modelos'
)
```

Interpretar capacidad real, presión y almacenamiento; una muestra no demuestra picos. PBS offline puede ser esperado. CT257: si ausente contrastar nodo, cluster, identidad y ACL antes de concluir pérdida o modificar permisos. No volcar config.yaml/.env, tokens, cookies, logs corporativos o datos de usuarios.

Siguientes checkpoints de solo lectura (no reunir todos ahora):
- CT250: OS/template/PVE, cgroup y passthrough exactos, driver userspace/cuBLAS, paquetes, CMake innecesario para release, unidad/drop-ins y rutas saneadas, hashes release/modelo/perfil, tipo/mount source y dueño. Comprobar artefactos sin repetir benchmark. Inventario de puertos/consumidores sin secretos; confirmar backup restaurable actual.
- Host: presupuesto RAM por modo y reservas, recuperación tras reinicio, inventario de IDs e IP (incluidos apagados, DHCP/ARP/DNS/IPAM de las dos sedes), storage, quotas y copia independiente. Reservar nuevos IDs/IP solo tras decisión.
- NAS: capacidad, NFS/SMB/SFTPGo, UID/GID, permisos, snapshots/copia/restore, datasets y flujos de entrada. PBS: última tarea exitosa, cobertura de discos/mounts, restore a ID nuevo y sin red de producción; no arrancar PBS sin autorización.
- Agente: inventario herramientas y acceso efectivo, perfiles, scripts privados custodiados, pin DonSeTch/BladeBro/Chromium, credenciales nuevas; verificar aprobación y controles externos, acceso Gijón/MikroTik sin ampliar reglas. Chat: consumidores y datos activos, branding y perfiles. Knowledge: índice real, versiones de modelos, manifests, locks, scripts y recuperación de corpus. Media y office: aislamiento, manifiestos, datos privados, dependencia GPU.

## Decisiones aún abiertas
D01: presupuesto y reparto de storage efectivo (tras primera salida). D02: IDs/IP/nombres y ACL/tokens por consumidor. D03: mecanismo mínimo reproducible, preferencia recetas nativas + provisión concreta supervisada; comparar Ansible solo si aporta valor. D04: recuperación GPU y exclusión mutua, PBS/restore y retención; D05: coexistencia QMD/DonSeTch y pruebas de aceptación. No volver a decidir motor/modelo, 6 LXC base, native LXC, ni reabrir benchmarks.
