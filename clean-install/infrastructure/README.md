# Infraestructura SKYNET - checkpoint 2026-12-22

Scripts originales capturados de los hosts operativos.
No contienen credenciales explicitas.
Las identidades, claves SSH y secretos se recuperan por separado.

## prxovi1

- pbs-nightly.sh: coordinador nocturno, cron 01:00.
- pbs-power-on.sh: encendido Tasmota y disponibilidad PBS.
- pbs-power-off.sh: apagado seguro con comprobaciones de actividad.
- pbs-backup-hook.sh: encendido previo a backups manuales.

## prxsky1

- backup-proxmox-config.sh: copia de configuracion hacia NAS.
- pbs-backup-hook.sh: encendido remoto de PBS.

## Politica PBS

- Datastore BCK2TB, servidor 192.168.0.242.
- SKYNET: diario, miembros del pool dinamicos.
- SKYDEV: domingos, miembros del pool dinamicos.
- SKYLAB: manual.
- Infraestructura diaria: 101,106,107,108,110,112,120.
- Pi-hole excluido; retirada futura tras migracion.
- Immich: backup del CT, no del volumen de fotografias.
- Retencion: 14 diarias, 8 semanales, 6 mensuales, 1 anual.
- Prune autonomo deshabilitado; gestion por coordinador.
- SMART miercoles, GC sabados, verify domingos.
- Ante fallo de copia, continuar otros grupos y omitir
  mantenimiento y apagado automatico.
- Informes: /var/lib/pbs-coordinator/reports/latest.json.
- Notificaciones PVE: mail-to-root; entrega pendiente de validar.

## Validacion

- Primer backup SKYNET: 2026-12-22 07:44:46, RC=0.
- Coordinador instalado y sintaxis validada.
- Inventario dinamico: SKYNET 6, SKYDEV 8.
- Rollback:
  /usr/local/sbin/pbs-nightly.sh.bak-20261222-080716
- Primera ejecucion nocturna real: pendiente.
- Proteccion de snapshots iniciales: pendiente.
- Restauracion aislada: pendiente.
- Integracion JARVIS: futura.

## Dependencias de reconstruccion

- SSH root entre hosts, claves privadas fuera de Git.
- Configuracion PBS, storage PVE y fingerprint.
- Cron y hook de vzdump.
- Tasmota y red interna.
- Script SMART residente en PBS, pendiente de capturar.
- Backup de MikroTik, pendiente de revision privada.
- Instalar scripts en /usr/local/sbin con permisos
  equivalentes a los originales.

La presencia de estos scripts en Git no autoriza su ejecucion
ni acredita una restauracion integral.
