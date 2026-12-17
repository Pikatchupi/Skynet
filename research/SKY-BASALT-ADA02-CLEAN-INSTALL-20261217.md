# SKY-BASALT-ADA02 — selección y receta de instalación limpia
Fecha 2026-12-17. Decisión del operador: aceptar Basalt-Ada 0.8.0-ada.1 + NVFP4 nativo + DFlash2 para clean install; mantener candidato actualmente activo, preservar rollback. Campaña de selección cerrada; aceptación de estabilidad prolongada y reconstrucción integral pendientes. No se han cambiado servicios en esta actualización documental.

## Artefactos fijados
- Release https://github.com/KurrynDev13/Basalt-Ada/releases/tag/v0.8.0-ada.1 ; Linux x64 tar: https://github.com/KurrynDev13/Basalt-Ada/releases/download/v0.8.0-ada.1/basalt-v0.8.0-ada.1-linux-x64.tar.gz ; 86646070 bytes; SHA256 local dba6dcebca08d82062e8dfe08c35611297c71d5111f37146a23518bb8aefa681 (contraste digest upstream pendiente). gzip/ELF/ldd/version OK; binario reporta 0.8.0.
- Modelo https://huggingface.co/jesdga/Qwen4-35B-A3B-Basalt ; revision e986e975935d96b01f491dd9f9bf4ca9dce112d5 ; archivo Qwen4-35B-A3B-NVFP4.basalt, 34384266513 bytes, SHA256 09bc931b1a7b8e2544fcc2b9d8c567f72e778fd4b4cbad0d7c21f7a74e3d07c0, coincide exactamente con LFS API. Descarga 7m12s. No conversión propia.
- Hardware observado CT250: RTX4060Ti 16GB SM89; driver 620.70.06 CUDA13.5, cuBLAS13.10.0; Python 3.13.5, uv 0.13.15. doctor sin problemas. RAM LXC 96 GiB según inventario anterior; doctor ve 187 GiB totales del host, no usar como límite del CT. Perfil experto reutilizado: research/artifacts/install01d-basalt/ (local /opt/basalt-ada/data/profiles/qwen4exp-40x256.prof, SHA256 ac2ea85465dc54f66cd829cc1d9bbfb322978048c5c14a6d506136bb38c5a40b según auditoría previa; verificar antes de copiar). Idoneidad óptima para NVFP4 no demostrada.
## Receta desde cero (reconstruida de instalación aislada validada, NO ejecutada aún en LXC nuevo)
Prerequisitos: driver/GPU passthrough, cuBLAS accesible al servicio, Python3.13, curl/wget/tar/systemd, almacenamiento de modelos montado. No copiar venv. Comandos dentro del LXC como root, usar login shell para PATH NVIDIA.
```bash
set -Eeuo pipefail
LAB=/opt/basalt-ada-080-lab
NEW="$LAB/basalt-v0.8.0-ada.1-linux-x64"
DEST=/mnt/modelos/basalt/native-jesdga
REV=e986e975935d96b01f491dd9f9bf4ca9dce112d5
MODEL=Qwen4-35B-A3B-NVFP4.basalt
mkdir -p "$LAB/tools" "$DEST"
cd "$LAB"
curl -fsSL https://github.com/KurrynDev13/Basalt-Ada/releases/download/v0.8.0-ada.1/basalt-v0.8.0-ada.1-linux-x64.tar.gz -o basalt-v0.8.0-ada.1-linux-x64.tar.gz
echo 'dba6dcebca08d82062e8dfe08c35611297c71d5111f37146a23518bb8aefa681  basalt-v0.8.0-ada.1-linux-x64.tar.gz' | sha256sum -c -
tar -xzf basalt-v0.8.0-ada.1-linux-x64.tar.gz
curl -fsSL https://github.com/astral-sh/uv/releases/download/0.13.15/uv-x86_64-unknown-linux-gnu.tar.gz -o "$LAB/tools/uv.tar.gz"
tar -xzf "$LAB/tools/uv.tar.gz" -C "$LAB/tools"
cd "$NEW"
"$LAB/tools/uv-x86_64-unknown-linux-gnu/uv" sync --locked --no-dev --python /usr/bin/python3.13
.venv/bin/python -c 'import numpy,jinja2,regex,yaml,tqdm,PIL,pypdf,psutil'
bin/basalt --version
bin/basalt doctor
wget -c "https://huggingface.co/jesdga/Qwen4-35B-A3B-Basalt/resolve/$REV/$MODEL" -O "$DEST/$MODEL"
echo "09bc931b1a7b8e2544fcc2b9d8c567f72e778fd4b4cbad0d7c21f7a74e3d07c0  $DEST/$MODEL" | sha256sum -c -
```
Restaurar perfil experto desde artefacto preservado, verificar hash y ajustar ruta explícitamente en clean install (no depender de árbol antiguo). La ruta que sigue es la observada en CT250.
```json
{
 "version":2,
 "models":[{"model":"/mnt/modelos/basalt/native-jesdga/Qwen4-35B-A3B-NVFP4.basalt","gpu":"0","max-context":131072,"kv":"int8","alias":"qwen4-base"}],
 "engine":{"expert-profile":"/opt/basalt-ada/data/profiles/qwen4exp-40x256.prof","resident-experts":true,"pool-workers":4,"ram-reserve-mib":6144,"prefill-cpu-share":0.6,"spec":8,"ple-io":"ram","vram-reserve-mib":1024,"drafter":"dflash2"},
 "server":{"host":"0.0.0.0","port":8134}
}
```
Guardar como /opt/basalt-ada-080-lab/ada080-native-nvfp4.json. Unidad candidata observada skynet-inference-ada02.service (drop-in 10-model.conf redefine ExecStart al JSON anterior):
```ini
[Unit]
Description=Skynet Basalt 0.8.0 Ada
After=network.target
Conflicts=skynet-inference.service
[Service]
Type=simple
WorkingDirectory=/opt/basalt-ada-080-lab/basalt-v0.8.0-ada.1-linux-x64
ExecStart=/opt/basalt-ada-080-lab/basalt-v0.8.0-ada.1-linux-x64/bin/basalt serve --config /opt/basalt-ada-080-lab/ada080-native-nvfp4.json --max-running 8 --health-loading 503
Restart=no
TimeoutStopSec=120
[Install]
WantedBy=multi-user.target
```
En LXC nuevo usar nombre definitivo y eliminar Conflicts si no existe unidad anterior; no habilitar automáticamente sin decisión del operador. Validar systemd-analyze verify, daemon-reload, start, journalctl y health loaded=true. Endpoint actual 192.168.0.164:8134/v1, alias qwen4-base, sin API key (riesgo pendiente de HTTPS/firewall/tokens, nunca publicar a Internet). Mantener misma URL para consumidores o actualizar explícitamente en migración. No arrancar dos motores simultáneos en GPU.
## Evidencia campaña
- B: motor 0.8.0 + modelo antiguo DFlash2: 118.7 t/s, 1024 tokens, 9.183s, TTFT .3s, VRAM14940MiB, carga26.7s, RAM pesos9.1GiB, KV ceiling904704.
- C: NVFP4 DFlash2 mismo prompt, 1024 tokens, 161.6 t/s, 6.987s, TTFT .2s, reasoning0, draft705/998, VRAM14962MiB, carga22.2s, RAM pesos6.4GiB, GPU pesos13.2GiB, ngram10.7GiB, KV ceiling907776. +36.1% frente a B; referencia histórica 100–108 t/s no benchmark pareado. Reinicio posterior25.5s. No atribuir equivalencia de calidad al benchmark.
- D: dmtp rechazado: has no dmtp section. Recuperación DFlash2 exitosa. No convertir ni añadir pesos.
- E1 relleno repetitivo: 8K y 64K 1/3 (copia repetitiva), 32K y 123K 3/3. E2 registros heterogéneos: 7893/31736/64386/121545 tokens, 3/3 cada uno, prefill4688/4168/4195/4103 t/s, total2.02/7.94/16.49/30.64s. No prueba equivalencia de calidad ni demuestra causa de fallos E1.
- F1 concurrencia corta: 1/4/8 peticiones, 1024 tokens por petición, 13/13 HTTP completadas, 145.35/275.50/371.61 t/s agregados, 7.05/14.87/22.04s, pico log412 t/s. No concurrencia de contextos largos validada.
- G1 cuatro smoke OK: tool call exacta (simulada), JSON válido, thinking off 0 tokens, on 163 con presupuesto solicitado512 (efectivo496); corte forzoso no probado. Cálculo RAIDZ1 correcto, detalles de ZFS no exhaustivamente fiables.
- H1 Hermes real: QMD ORA-01552 p2204, DonSeTch search/fetch, terminal, Proxmox MCP y skill; informe final, descubrimiento ineficiente de Hound y bucle de errata, afirmación de edición Oracle9i sin evidencia. No atribuir regresión sin A/B. H2 Open WebUI real: consulta ZFS/LVM con QMD y DonSeTch, citas locales y externas, matiz DM integrity; respuesta final completa, no auditoría independiente de cada cita. QMD status 118805 unidades indexadas, 11 colecciones, 0 pendientes embedding; no confundir unidades con PDFs ni asumir nuevo corpus MinerU promovido.
- Logs locales: $LAB/result-nvfp4-dflash2.json, context-validation.txt, context-validation-v2.txt, concurrency-validation.txt, api-validation.txt; no exportados íntegramente a GitHub. Engine log /root/.cache/basalt/2b6e2668d86e1b56/engine.log. Preservar evidencia saneada si hace falta; no volcar sesiones/secretos.
## Rollback y continuidad
CT250: unidad original skynet-inference.service intacta, /opt/basalt-ada/bin/basalt, /root/skynet-lab/b15d-operational.json, modelo antiguo /mnt/modelos/basalt/dflash2-experiments/basalt-final-20261212T104324Z/Qwen4-35B-A3B-UD-Q4_K_XL-v3-DFlash2.basalt. Con ventana y clientes inactivos: systemctl stop skynet-inference-ada02; systemctl start skynet-inference; verificar health loaded y generación. No borrar artefactos antiguos. ADA02-I1: promoción operativa ejecutada por el operador el 2026-12-17. Unidad original inactive/disabled; unidad nueva active/enabled, health status ok, loaded=true, max_context=131072. Se usaron systemctl disable/enable sin --now; sin reinicio del servicio. Arranque real tras reboot todavía no probado. Rollback persistente: deshabilitar nueva unidad y habilitar original además de intercambiar servicios en ventana autorizada.
## Parámetros y pendientes
Mantener int8, spec8, 8 slots, perfil actual, pool4, prefill CPU .6, reservas y ple-io RAM. No perseguir k8v4/k8v5/NVFP4 KV, MXFP8, DMTP, más slots o tuning perfil sin problema medible. Nuevos controles nativos: thinking-loop-tokens (corta repetición de un token, no necesariamente bucle semántico), thinking-max-codeblocks, force-call-on-reopen, answer-room, fit-max-tokens, idle-sleep; no activados ni aceptados. Prioridad: observar compresión automática Hermes/UI con modelo nuevo; medir caso real de bucle y ajustar instrucciones/skills antes de guardrails globales; si procede probar límite de thinking aislado, incluyendo corte y respuesta final. fit-max-tokens solo si 400 por exceso de contexto en práctica; idle-sleep solo si necesidad GPU compartida, probar wake y latencia. Validar estabilidad y calidad real, seguridad, arranque tras reboot y PBS restore antes de retirar original. No abrir nueva campaña de rendimiento.

## ADA02-I1 — promoción operativa
Verificado por salida del operador: symlink antiguo eliminado, nuevo symlink multi-user.target.wants creado; original inactive/disabled, nuevo active/enabled; API saludable. Selección y persistencia configurada completadas. No se ha probado reboot ni estabilidad prolongada. Mantener original intacto.
