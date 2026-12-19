#!/bin/bash
# SKY-MEDIA-PILOT03 — runner autónomo de generación (CT261) — v2 con correcciones pre-ejecución
# Orden: i2v_corto (smoke 480x480x49@24fps) -> t2v (704x480x121@24fps) -> i2v (704x480x121@24fps)
# Correcciones v2:
#  - POST /prompt con wrapper nativo {"prompt": ..., "client_id": ...} (server.py:1211).
#  - Éxito verificado: status.status_str=="success" AND status.completed==true AND outputs
#    no vacíos AND fichero de vídeo nuevo en disco (entrada en history != ejecución correcta).
#  - Limpieza ante error/timeout: trap EXIT detiene muestreador y unidad ComfyUI.
#  - Prueba corta I2V primero; workflows originales (704x480x121) conservados sin cambios de resolución.
set -u
W=/root/skynet-pilot03
LOG=$W/run.log
PY=/opt/ComfyUI/.venv/bin/python
OUTDIR=/opt/ComfyUI/output
UNIT=skynet-media-pilot03
URL=http://127.0.0.1:8188
SAMPLER_PID=""
FAIL=0

ts() { date -Is; }
log() { echo "[$(ts)] $*" >> "$LOG"; }

cleanup() {
  log "CLEANUP: deteniendo muestreador y ComfyUI ($UNIT)"
  [ -n "$SAMPLER_PID" ] && kill "$SAMPLER_PID" 2>/dev/null
  systemctl stop "$UNIT" 2>/dev/null
  systemctl reset-failed "$UNIT" 2>/dev/null
  log "CLEANUP: completado"
}
trap cleanup EXIT

sampler() {
  while :; do
    echo "TS $(date -Is)" >> "$W/vram_samples.jsonl"
    curl -s -m 3 "$URL/system_stats" >> "$W/vram_samples.jsonl" 2>/dev/null
    echo >> "$W/vram_samples.jsonl"
    sleep 5
  done
}

build_payloads() {
  "$PY" - "$W" <<'PYEOF'
import json, sys
w = sys.argv[1]
for lbl in ("i2v_corto", "t2v", "i2v"):
    wf = json.load(open(f"{w}/workflow_{lbl}_api.json"))
    with open(f"{w}/payload_{lbl}.json", "w") as f:
        json.dump({"prompt": wf, "client_id": "sky-media-pilot03"}, f, ensure_ascii=False)
print("payloads OK")
PYEOF
}

# POST /prompt nativo; código HTTP y cuerpo a ficheros separados
post_prompt() { # $1=label
  local lbl="$1" code
  code=$(curl -s -o "$W/response_$lbl.json" -w '%{http_code}' -m 60 \
    -X POST -H 'Content-Type: application/json' \
    --data-binary @"$W/payload_$lbl.json" "$URL/prompt")
  echo "$code" > "$W/httpcode_$lbl.txt"
  log "$lbl: POST /prompt HTTP $code"
  [ "$code" = "200" ]
}

# Veredicto del history: pending | success | success_no_outputs | error:<msg>
history_verdict() { # $1=label $2=prompt_id
  "$PY" - "$W/history_$1.json" "$2" <<'PYEOF'
import json, sys
try:
    d = json.load(open(sys.argv[1]))
except Exception:
    print("pending"); sys.exit()
e = (d or {}).get(sys.argv[2])
if not e:
    print("pending"); sys.exit()
s = e.get("status") or {}
msgs = s.get("messages") or []
if s.get("status_str") == "success" and s.get("completed") is True:
    outs = e.get("outputs") or {}
    print("success" if outs else "success_no_outputs")
else:
    print(("error:" + str(msgs[0])[:300]) if msgs else "error:not_completed")
PYEOF
}

run_job() { # $1=label $2=timeout_s $3=filename_prefix
  local lbl="$1" tmax="$2" prefix="$3" i st pid newf
  log "$lbl: === INICIO ==="
  ls -1 "$OUTDIR" 2>/dev/null | grep "^${prefix}_" | sort > "$W/out_before_$lbl.txt"
  if ! post_prompt "$lbl"; then
    log "$lbl: FAIL en POST — respuesta: $(head -c 500 "$W/response_$lbl.json")"; FAIL=1; return 1
  fi
  pid=$("$PY" -c 'import json,sys; print(json.load(open(sys.argv[1])).get("prompt_id",""))' "$W/response_$lbl.json" 2>/dev/null)
  if [ -z "$pid" ]; then
    log "$lbl: FAIL — sin prompt_id: $(head -c 500 "$W/response_$lbl.json")"; FAIL=1; return 1
  fi
  log "$lbl: prompt_id=$pid"
  st="pending"
  for i in $(seq 1 $((tmax / 2))); do
    curl -s -m 5 "$URL/history/$pid" > "$W/history_$lbl.json" 2>/dev/null
    st=$(history_verdict "$lbl" "$pid")
    case "$st" in
      success) break ;;
      error:*) log "$lbl: FAIL — status error: $st"; FAIL=1; return 1 ;;
      success_no_outputs)
        log "$lbl: FAIL — success pero outputs vacíos"; FAIL=1; return 1 ;;
    esac
    sleep 2
  done
  if [ "$st" != "success" ]; then
    log "$lbl: TIMEOUT/FALLO tras ${tmax}s — último estado: $st"; FAIL=1; return 1
  fi
  # Verificación de fichero en disco
  ls -1 "$OUTDIR" 2>/dev/null | grep "^${prefix}_" | sort > "$W/out_after_$lbl.txt"
  newf=$(comm -13 "$W/out_before_$lbl.txt" "$W/out_after_$lbl.txt" | head -1)
  if [ -n "$newf" ] && [ -s "$OUTDIR/$newf" ]; then
    log "$lbl: OK — vídeo generado: $newf ($(stat -c%s "$OUTDIR/$newf") bytes)"
  else
    log "$lbl: FAIL — history success pero NO hay fichero de vídeo para prefix $prefix"; FAIL=1; return 1
  fi
  log "$lbl: === FIN OK ==="
}

log "=== INICIO run_pilot03 v2 ==="
if ! build_payloads >> "$LOG" 2>&1; then
  log "ABORTO: no se pudieron construir los payloads"; exit 1
fi
systemctl reset-failed "$UNIT" 2>/dev/null
systemd-run --unit="$UNIT" --uid=comfyui --working-directory=/opt/ComfyUI \
  --property=RuntimeMaxSec=5400 \
  /opt/ComfyUI/.venv/bin/python main.py --listen 127.0.0.1 --port 8188 >> "$LOG" 2>&1

code=000
for i in $(seq 1 90); do
  code=$(curl -s -o /dev/null -w '%{http_code}' -m 3 "$URL/system_stats")
  [ "$code" = "200" ] && break
  sleep 2
done
log "ComfyUI /system_stats HTTP $code"
if [ "$code" != "200" ]; then log "ABORTO: ComfyUI no responde"; exit 1; fi

curl -s "$URL/system_stats" > "$W/system_stats_before.json"
sampler & SAMPLER_PID=$!

run_job i2v_corto 600 SKY-MEDIA-PILOT03_i2v_corto
run_job t2v 1800 SKY-MEDIA-PILOT03_t2v
run_job i2v 1800 SKY-MEDIA-PILOT03_i2v

kill "$SAMPLER_PID" 2>/dev/null; SAMPLER_PID=""
curl -s "$URL/system_stats" > "$W/system_stats_after.json"
log "RESUMEN: FAIL=$FAIL (0 = los tres trabajos OK)"
ls -la "$OUTDIR" >> "$LOG" 2>&1
log "=== FIN run_pilot03 ==="
exit $FAIL