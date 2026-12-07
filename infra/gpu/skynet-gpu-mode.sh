#!/usr/bin/env bash
# Run as root on prxsky1. No persistent service configuration changes.
set -Eeuo pipefail
GEMMA=llama-server-gemma-optimized.service
TEIGPU=tei-gpu.service
LLM=http://192.168.0.164:8080
TEI=http://192.168.0.171:6380
CPU=http://192.168.0.171:6381
MODE=status
if (( $# )); then MODE=$1; fi
[[ $EUID -eq 0 && $(hostname -s) == prxsky1 ]] || { echo "Run as root on prxsky1"; exit 1; }
case "$MODE" in chat|index|status) ;; *) echo "Usage: $0 {status|chat|index}"; exit 2;; esac
exec 9>/run/lock/skynet-gpu-mode.lock
flock -n 9 || { echo "Another mode switch is running"; exit 1; }
log(){ printf '%s %s\n' "$(date -Is)" "$*"; }
active(){ pct exec "$1" -- systemctl is-active --quiet "$2"; }
state(){
  for pair in "250 $GEMMA" "256 $TEIGPU"; do
    read -r ct unit <<< "$pair"
    printf 'CT%s %s: ' "$ct" "$unit"
    pct exec "$ct" -- systemctl is-active "$unit" || true
  done
  printf 'TEI CPU: '
  if curl -fsS --max-time 5 "$CPU/health" >/dev/null; then echo OK; else echo UNAVAILABLE; fi
  nvidia-smi
}
wait_health(){
  local url=$1
  for ((i=0;i<120;i++)); do
    if curl -fsS --max-time 5 "$url/health" >/dev/null 2>&1; then return 0; fi
    sleep 2
  done
  return 1
}
gpu_free(){
  local pids
  pids=$(nvidia-smi --query-compute-apps=pid --format=csv,noheader,nounits) || return 1
  [[ -z $(printf '%s' "$pids" | tr -d '[:space:]') ]] || {
    log "GPU still has compute processes; refusing to start another model: $pids"
    return 1
  }
}
verify_gemma(){
  wait_health "$LLM" &&
  curl -fsS --max-time 10 "$LLM/v1/models" |
    python3 -c 'import json,sys; x=json.load(sys.stdin); assert any("gemma-4-26b" in m["id"].lower() for m in x["data"]); print("Gemma model verified")'
}
verify_tei(){
  wait_health "$TEI" &&
  curl -fsS --max-time 10 "$TEI/info" |
    python3 -c 'import json,sys; x=json.load(sys.stdin); assert "bge-m3" in x["model_id"].lower(); assert x["model_dtype"]=="float16"; assert x["model_type"]["embedding"]["pooling"]=="cls"; assert x["auto_truncate"] is False; assert x["max_batch_tokens"]==16384 and x["max_client_batch_size"]==32; print("TEI GPU model and parameters verified")'
}
restore_chat(){
  log "Attempting restoration of CHAT"
  pct exec 256 -- systemctl stop "$TEIGPU" &&
  gpu_free &&
  pct exec 250 -- systemctl start "$GEMMA" &&
  verify_gemma
}
if [[ $MODE == status ]]; then state; exit 0; fi
curl -fsS --max-time 5 "$CPU/health" >/dev/null || { log "TEI CPU unavailable; no changes made"; exit 1; }
# Check both containers are reachable before taking action.
pct exec 250 -- true
pct exec 256 -- true
if [[ $MODE == index ]]; then
  if active 256 "$TEIGPU" && ! active 250 "$GEMMA"; then verify_tei; state; exit 0; fi
  log "Switching to INDEX. Chat inference will be interrupted."
  pct exec 250 -- systemctl stop "$GEMMA"
  if active 250 "$GEMMA"; then log "Gemma still active"; exit 1; fi
  if ! active 256 "$TEIGPU"; then
    gpu_free
    if ! pct exec 256 -- systemctl start "$TEIGPU"; then
      restore_chat || log "Automatic restoration failed; inspect services."
      exit 1
    fi
  fi
  if ! verify_tei; then
    log "TEI verification failed."
    restore_chat || log "Automatic restoration failed; inspect services."
    exit 1
  fi
else
  if active 250 "$GEMMA" && ! active 256 "$TEIGPU"; then verify_gemma; state; exit 0; fi
  log "Switching to CHAT. Operator must confirm indexing has finished before invoking this command."
  pct exec 256 -- systemctl stop "$TEIGPU"
  if active 256 "$TEIGPU"; then log "TEI GPU still active"; exit 1; fi
  if ! active 250 "$GEMMA"; then
    gpu_free
    pct exec 250 -- systemctl start "$GEMMA"
  fi
  verify_gemma || { log "Gemma verification failed; inspect service logs"; exit 1; }
fi
state
log "MODE $MODE VERIFIED"
