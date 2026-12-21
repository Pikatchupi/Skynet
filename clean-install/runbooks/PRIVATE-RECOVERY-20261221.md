# ACCESS05 — custodia de credenciales SKYNET, cierre 21–22/12/2026

**PASS**: respaldo local cifrado, prueba de descifrado y SHA256 de los cuatro archivos internos, checksum externo y copia en un segundo host comprobada por el operador. Resultado no equivale a restore integral, snapshot, PBS ni copia fuera de sede. No contiene el repositorio las credenciales, passphrase, archivos TAR/GPG, headers de API ni private keys.

## Localización exacta
- Origen prxsky1 (192.168.0.245): `/root/skynet-deployment/private/`
- Segunda copia prxovi1 (192.168.0.241): `/root/skynet-recovery/prxsky1/`
- En ambas: `skynet-credentials-20261221-235523.tar.gpg` (97 KiB), `skynet-credentials-20261221-235523.tar.gpg.sha256` (109 B), `README.md` (902 B); propietario root, modo 0600, directorio 0700 privado.
- Cifrado simétrico GnuPG AES256 (CFB), una passphrase de recuperación exclusiva bajo custodia del operador (guardar separada, entrada de KeePass «SKYNET — Recuperación de credenciales»). No confundir con ninguna contraseña de NPM, Proxmox, RouterOS, GitHub ni Hermes. No afirmar que se guardó esa entrada si el operador no lo confirma.

## Contenido y límites
Cuatro TAR.GZ internos y SHA256SUMS:
- agent-274.tar.gz (~73 KiB): identidad del agente, configuración privada y mecanismos de acceso, skills de infraestructura/repositorio, SOUL/MEMORY, SSH y configuración de MCP DonSeTch. Identidades externas no deben regenerarse por cada instalación de Hermes.
- office-271.tar.gz (~25 KiB): configuración Open Terminal (REST y MCP independientes) y SSH.
- chat-276.tar.gz (~396 B): configuración privada de servicio Open WebUI.
- proxmox-prxsky1.tar.gz (~865 B): configuración privada de identidades/ACL/tokens del host.
- El inventario exacto de rutas dentro de los TAR debe obtenerse localmente al recuperar; no exportar su contenido. No copiar archivos de tokens/usuarios completos encima de otro host/cluster. Copias de clientes no sustituyen estado de servidor, especialmente prxovi1.
- No hay evidencia de incluir DB Open WebUI/data, todos los homes Office, archivos de usuarios, corpus QMD, modelos, branding, cookies/sesiones de navegador, claves de servidor/usuarios completas ni ACL/token database de prxovi1. Backup de configuración/credenciales parcial, no reinstalación desde cero independiente. Usar recetas versionadas, completar otros respaldos antes de retirar entornos.

## Evidencia de ejecución
1. Preparación en tmpfs: /run/skynet-private-20261221-235523, cuatro TAR con modo 0600 + SHA256SUMS. Verificación de listado y checksum internos PASS.
2. Primer GPG con pinentry interactivo falló (agent timeout); no válido. Se repitió con entrada de contraseña por consola y pinentry loopback; cifrado final generado a las 23:59 CET.
3. Descifrado en temporal privado, GPG reportó AES256.CFB y 1 passphrase; los cuatro SHA256 internos OK, checksum del GPG OK. README local escrito y temporales de preparación/validación sin cifrar limpiados. No conservar plaintext.
4. Copia SCP preservando modos, las tres piezas a prxovi1; checksum en destino verificado OK, listado de tres ficheros 0600 y salida **PASS - COPIA EXTERNA VERIFICADA**. Es una copia en otro equipo de la misma sede, no off-site. No se hizo restore en un servicio.

Bloque original de verificación/copia exterior (ya ejecutado, no repetir salvo nuevo respaldo o necesidad):
```bash
(
set -Eeuo pipefail
BASE=/root/skynet-deployment/private
DEST=/root/skynet-recovery/prxsky1
FILE=skynet-credentials-20261221-235523.tar.gpg
ssh root@192.168.0.241 "install -d -m 700 '$DEST'"
scp -p "$BASE/$FILE" "$BASE/$FILE.sha256" "$BASE/README.md" "root@192.168.0.241:$DEST/"
ssh root@192.168.0.241 "cd '$DEST' && sha256sum -c '$FILE.sha256' && ls -lh"
echo "PASS - COPIA EXTERNA VERIFICADA"
)
```
La conexión root es la del operador, no un permiso otorgado a Hermes.

## Recuperación (procedimiento, no restore ensayado)
Verificar checksum externo, descifrar en /run con umask 077 y contraseña introducida de manera silenciosa, sin argv, history ni logs; comprobar nombres de archivos antes de extraer y SHA256SUMS dentro. Inspeccionar manifiesto de rutas bajo control del operador sin volcar valores. Restaurar solo lo necesario al host/CT/usuario correcto, después de copia de destino, comprobación de identidad y permisos; no sobreescribir /etc/pve/user.cfg o token.cfg globalmente. Validar DNS/TLS, GET real de cada API, Git SSH, Office REST/MCP/SFTP, DonSeTch y login; conservar la identidad persistente si el servidor aún la reconoce. Eliminar temporales descifrados al concluir. Mantener passphrase fuera de Git y fuera del propio archivo. Si se pierde la passphrase o se revoca un token, no prometer recuperación; usar acceso administrativo del operador para rotación localizada.

Al modificar credenciales o skills, generar versión nueva, verificarla, copiarla a segundo host y actualizar este registro, conservar versión anterior conforme a política. Próximos gates: copia de custodia fuera de sede/PBS cuando esté disponible, backup completo de datos y artefactos, restore aislado real, inventario de prxovi1 y recuperación de claves lado servidor. 
