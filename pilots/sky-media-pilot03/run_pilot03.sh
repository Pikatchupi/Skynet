#!/bin/bash
# SKY-MEDIA-PILOT03 — runner autónomo de generación (CT261)
# Arranca ComfyUI transitorio, ejecuta T2V e I2V (Wan 2.2 TI2V 5B),
# muestrea VRAM, detiene ComfyUI y deja evidencia en /root/skynet-pilot03/.
set -u
W=/root/skynet-pilot03
LOG=$W/run.log
PY=/opt/ComfyUI/.venv/bin/python
ts() { date -Is; }
log() { echo "[$(ts)] $*" >> "$LOG"; }

# Muestreador VRAM/system_stats cada 5 s
sampler() {
  while :; do
    curl -s -m 3 http://127.0.0.1:8188/system_stats >> "$W/vram_samples.jsonl" 2>/dev/null
    echo >> "$W/vram_samples.jsonl"
    sleep 5
  done
}

post() { curl -s -X POST -H 'Content-Type: application/json' --data-binary @"$1" http://127.0.0.1:8188/prompt; }

poll() { # $1=prompt_id $2=etiqueta ; guarda history como evidencia
  local id="$1" lbl="$2" i st
  for i in $(seq 1 900); do  # hasta 30 min
    st=$(curl -s -m 5 "http://127.0.0.1:8188/history/$id" | "$PY" -c 'import json,sys
try:
    d=json.load(sys.stdin); print("done" if d else "pending")
except Exception: print("pending")' 2>/dev/null)
    if [ "$st" = "done" ]; then
      curl -s "http://127.0.0.1:8188/history/$id" > "$W/history_$lbl.json"
      return 0
    fi
    sleep 2
  done
  return 1
}

run_one() { # $1=workflow.json $2=etiqueta
  local wf="$1" lbl="$2" r pid
  log "$lbl: POST $wf"
  r=$(post "$wf")
  echo "$r" > "$W/response_$lbl.json"
  pid=$(echo "$r" | "$PY" -c 'import json,sys; print(json.load(sys.stdin).get("prompt_id","ERROR"))' 2>/dev/null)
  log "$lbl: prompt_id=$pid"
  if [ "$pid" = "ERROR" ]; then log "$lbl: ERROR en respuesta: $r"; return 1; fi
  if poll "$pid" "$lbl"; then log "$lbl: COMPLETADO"; else log "$lbl: TIMEOUT/FALLO (id=$pid)"; return 1; fi
}

log "=== INICIO run_pilot03 ==="
systemctl reset-failed skynet-media-pilot03.service 2>/dev/null
systemd-run --unit=skynet-media-pilot03 --uid=comfyui --working-directory=/opt/ComfyUI \
  --property=RuntimeMaxSec=5400 \
  /opt/ComfyUI/.venv/bin/python main.py --listen 127.0.0.1 --port 8188 >> "$LOG" 2>&1

code=000
for i in $(seq 1 90); do
  code=$(curl -s -o /dev/null -w '%{http_code}' -m 3 http://127.0.0.1:8188/system_stats)
  [ "$code" = "200" ] && break
  sleep 2
done
log "ComfyUI /system_stats HTTP $code"
if [ "$code" != "200" ]; then log "ABORTO: ComfyUI no responde"; systemctl stop skynet-media-pilot03.service 2>/dev/null; exit 1; fi

curl -s http://127.0.0.1:8188/system_stats > "$W/system_stats_before.json"
sampler & SAMPLER_PID=$!

run_one "$W/workflow_t2v_api.json" t2v
run_one "$W/workflow_i2v_api.json" i2v

kill "$SAMPLER_PID" 2>/dev/null
curl -s http://127.0.0.1:8188/system_stats > "$W/system_stats_after.json"
systemctl stop skynet-media-pilot03.service 2>/dev/null
log "ComfyUI detenido"
log "--- output ---"
ls -la /opt/ComfyUI/output/ >> "$LOG" 2>&1
log "=== FIN run_pilot03 ==="