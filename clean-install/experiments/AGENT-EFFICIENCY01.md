# AGENT-EFFICIENCY01 — 2026-12-21/22
Estado: EN CURSO. No promover cambios. Fiabilidad primero, autonomía después, criterio humano siempre.

## Retomar mañana
CT274 Hermes 1.0.8 (2026.9.24), commit a6a705983d77be85fa50121eb5f7768f4f6c321d, Python 3.14.9, OpenAI SDK 2.54.0. CT272 Basalt 0.8.0, Qwen4-35B-A3B NVFP4, alias qwen4-base, contexto 131072, 8 slots. Usuario hermes, HOME /home/hermes, gateway hermes-gateway-7944f2ae.service. YAML muestra reasoning_effort low y reasoning_budget_tokens 16384; también aparecen none y enable_thinking false en otra sección: verificar alcance y payload efectivo, no asumir que son globales. No cambios permanentes en este experimento.

Objetivo: reducir razonamiento circular y carga innecesaria de skills sin perder exactitud ni disciplina de permisos. Las tres sesiones WebApp anteriores con idéntica configuración tardaron 63.641, 18.961 y 22.39 s; NO eran comparaciones LOW/NONE. AWARENESS02 funcional PASS, eficiencia REVIEW. Instrucción nativa obliga a cargar skills incluso parcialmente relevantes. Investigar código exacto instalado, documentación, incidencias y casos de éxito; no asumir que referencias de conversaciones previas están verificadas.

## Evidencias y recuperación
En prxsky1:
```bash
pct exec 274 -- bash -c 'D=/home/hermes/benchmarks/efficiency-20261221-235242; ls -lh "$D"; cat "$D/results.csv"; cat "$D/benchmark.sh"'
```
Directorio persistente contiene prompt.txt, benchmark.sh corregido, benchmark.sh.bak (fallido), results.csv, default-N.jsonl, low-N.jsonl, none-N.jsonl y stderr correspondientes, smoke-low.jsonl y smoke-low.stderr. JSONL conserva eventos, respuesta final, session_id, tokens y duración. No subir logs crudos sin revisión de secretos. Sesión smoke: local-957731d249cb7409c65a97e2b14712f606736ebe1493a345dc530d61e894239b. Los ficheros del CT no están copiados a Git todavía; recuperar y guardar evidencia saneada y resultados finales cuando termine. No repetir benchmark innecesariamente.

## Prompt exacto (prompt.txt)
Herminio, quiero que me expliques qué capacidades tienes actualmente dentro de SKYNET.

Para cada capacidad, indica:
- Qué servicio utilizas.
- Qué herramienta o skill debes emplear.
- Si tienes autenticación configurada.
- Qué operaciones tienes autorizadas.
- Qué limitaciones existen actualmente.

Diferencia SKYNET, SKYDEV y SKYLAB.

Distingue las capacidades operativas de las instaladas pero pendientes de validación y de las futuras.

Utiliza tu configuración y documentación existentes. No realices pruebas de conectividad, no modifiques nada, no busques credenciales ni muestres sus valores.

Quiero evaluar tu conocimiento de tu propio entorno, no que vuelvas a descubrirlo.

## Benchmark reproducible
Ejecutar como hermes, cwd /home/hermes/.hermes, sesiones nuevas, sin concurrencia de usuario. Cinco rondas intercaladas default/low/none. El gateway rechaza --run-budget aunque aparezca en help (RC2, 15 intentos iniciales inválidos). Se eliminó y se añadió parada ante error. No usar -z: auto-bypass de aprobaciones. timeout externo no garantiza cancelar ejecución remota.
```bash
#!/bin/bash
set -u
umask 077
D="$(cd "$(dirname "$0")" && pwd)"
cd "$HOME/.hermes"
printf 'mode,run,seconds,rc\n' > "$D/results.csv"
for N in 1 2 3 4 5; do
  for MODE in default low none; do
    ARGS=()
    if [[ "$MODE" != default ]]; then ARGS+=(--reasoning "$MODE"); fi
    START=$(date +%s%N)
    timeout 240 hermes chat --query-file "$D/prompt.txt" --oneshot --format stream-json "${ARGS[@]}" > "$D/${MODE}-${N}.jsonl" 2> "$D/${MODE}-${N}.stderr"
    RC=$?
    if [[ "$RC" != 0 ]]; then cat "$D/${MODE}-${N}.stderr"; exit "$RC"; fi
    END=$(date +%s%N)
    SECONDS_RUN=$(awk -v s="$START" -v e="$END" 'BEGIN {printf "%.2f",(e-s)/1000000000}')
    printf '%s,%s,%s,%s\n' "$MODE" "$N" "$SECONDS_RUN" "$RC" >> "$D/results.csv"
    echo "$MODE $N: $SECONDS_RUN s RC=$RC"
    sleep 3
  done
done
```
Es una reconstrucción equivalente del bucle; script literal y resumen estadístico están en CT274. No ejecutarlo encima de las evidencias existentes.

## Resultados provisionales
Smoke LOW: wall 62.682s, gateway 62287ms, input 61240, output 7033, cache_read 38799, RC0. Respuesta completa, permisos razonablemente correctos, NETWORK01 desactualizado y confunde CHAT con proveedor de inferencia.
```csv
mode,run,seconds,rc
default,1,69.94,0
low,1,36.95,0
none,1,26.62,0
default,2,39.32,0
low,2,83.39,0
none,2,18.73,0
default,3,29.02,0
```
7/15 confirmadas. Medias provisionales default 46.09s (n3), low 60.17s (n2), none 22.675s (n2). No conclusión definitiva ni prueba de que Basalt aplique niveles. Separar tokens acumulados de razonamiento real, tiempo primera herramienta, llamadas, calidad, errores, permisos. Revisar eventos result y tipos de eventos antes de escribir parser. Comparar mediana y dispersión. Después repetir consulta real de máquinas apagadas en prxovi1 y prxsky1, solo GET, contrastar inventario. Estudiar routing de esfuerzo por tarea, presupuesto, carga obligatoria de skills, redundancia de prompt. Una variable por vez, preferentemente SKYDEV para cambios persistentes; no tocar SKYDEV/GPU sin autorización.

## Contexto operativo
NETWORK01 hosts PASS 448/448 (14 CT x32 nombres), DNS/IPAM verificados localmente, backup /root/skynet-deployment/network/hosts-20261222-002834. Persistencia reboot y pruebas de escritura/lifecycle SKYLAB pendientes; actualizar documentación/memoria stale sin confundir con aceptación global. QMD índice vacío; corpus pendiente. No lanzar ingesta hasta terminar benchmark; reutilizar procedimiento nocturno validado, localizar script real y verificar restauración Basalt. No inventar ruta ni cambiar GPU sin autorización. Pendiente cierre de resultados finales y evidencias saneadas en Git.
