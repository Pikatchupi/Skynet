# Punto de control — 2026-12-02

## Entorno
Proxmox, CT250 llama.cpp, Ryzen 9 7900, 192 GB RAM, RTX 4060 Ti 16 GB. Motor b12413 dd099a6bf. Proyecto local /opt/skynet-benchmark/skynet-reliability. Modelos /mnt/modelos/gguf. Servicio activo en último inventario: llama-server-gptoss-optimized.service (8080); llama-server.service inactivo.

## Completado
GPT-OSS MXFP4: screen de 120 casos por perfil.
| Perfil | Correctos | JSON estricto | Segundos |
|---|---:|---:|---:|
| base |108|72|422|
| high |108|102|2591|
| high-temp-low |110|105|2433|
| low |86|35|150|
| temp-low |106|66|373|
| documented |103|63|1536|

Resultados screen-gptoss-* en raíz; documented en results/gptoss-documented-screen-20261202-172612. Documented: 13 errores de tipo lista vs entero y 4 recuentos incorrectos; tool/error 48/48, unknown 24/24.
Diagnóstico JSON Schema: corrigió 6/7 casos extract/audit previamente fallidos; dos casos con herramientas fallaron sin llamadas reales. No combinar schema y tools en una petición con configuración actual. Trazas diagnostics/gptoss-schema-20261202-185551. No continuar exploración GPT-OSS ahora.

## Próxima acción exacta
Se entregó un bloque para añadir seis perfiles a profiles.json con copia de seguridad, ejecutar selftest.py y simular run.py. Ejecución confirmada: 26 perfiles totales, ambos selftest PASS, seis comandos dry-run correctos. Siguiente paso: detener explícitamente GPT-OSS y validar arranque real y herramientas, sin modificar servicios persistentes.
Cola propuesta: qwen-precise, qwen-agent-preserve, qwen-general, gemma-official-fit, gemma-official-cpumoe, lfm-official-qad (120 screen cada uno), GPT-OSS high-temp-low (300 holdout, semillas nuevas). Total previsto 1020; duración incierta. No se ha iniciado.
run.py existente arranca procesos propios en 18080 y verifica salud y contexto; no restaura servicios, no guarda props por sí mismo y su guardia omite el servicio gptoss-optimized. Parar explícitamente dicho servicio antes de arrancar pruebas y comprobar ausencia de otros procesos. No reescribir benchmark sin necesidad. Validar smoke tests incluyendo herramientas y plantilla, registrar configuración efectiva. Revisar interacción con PBS 01:00 antes del lanzamiento.
No sobreescribir resultados. No descargar candidatos nuevos durante esta fase.

## Perfiles creados (pendientes de validar en ejecución)
Qwen3.6-35B-A3B-UD-IQ3_S.gguf, 131072: temp .6/presence 0 (precise y preserve); temp 1/presence 1.5 (general); top_p .95, top_k 20, min_p 0, repeat 1, thinking true. Preserve solo variante agente, verificar plantilla y motor.
Gemma gemma-4-26B-A4B-it-Q8_0.gguf, 65536: temp 1, top_p .95, top_k 64, thinking; FIT automático frente a CPU MoE completo. Verificar reasoning durante herramientas.
LFM LFM2.5-24B-A2B-QAD-Q4_0.gguf, 65536: temp .1, top_k 50, repeat 1.05, top_p 1 como propuesta.
Motor común propuesto: Jinja, slots 1, F16 KV, flash-attn on, fit on, fit-target 2048, fit-ctx igual al contexto, ngl auto, no-context-shift, reasoning auto, spec-type none. Estos son ajustes locales, no réplicas completas de casos externos.
GPT-OSS holdout: recuperar exactamente perfil y configuración efectiva del screen ganador antes de lanzar.

## Documentación
Repositorio privado Pikatchupi/Skynet; no almacenar secretos. No hay sincronización automática desde servidor. Base KeePass de proyecto solo si surge necesidad futura.

## Validación Qwen Precise — 2026-12-02
Servicio GPT-OSS detenido explícitamente; sin otros llama-server antes de iniciar. Qwen Precise arrancado manualmente en 18080, PID CT 482. Log diagnostics/night-preflight/qwen-precise.server.log y props qwen-precise.props.json. Health OK, contexto 131072, 1 slot, plantilla declara tools y preserve reasoning, especulación none. VRAM reposo 13912/16380 MiB, durante actividad 13936 MiB, sin swap. /props defaults temp 1 y min_p .05: perfil los sobreescribe en petición, aplicación efectiva pendiente verificar. Motor recomienda --load-mode none por CPU tensor overrides con mmap; pendiente futura optimización, no cambiar aún. Smoke seed11 limit5: extract-0 PASS 150.26s; audit-0 PASS 81.68s; tool-0 PASS 16.92s; unknown-0 PASS 22.10s; error-0 PASS 20.32s. Total 5/5, strict 5/5, critical 0, 291.292s. Siguiente paso: inspeccionar trazas/tokens/timings y parámetros efectivos, detener solo PID de prueba verificado, validar perfiles restantes con runner existente. No iniciar otro modelo simultáneamente. Batería completa aún no iniciada.
