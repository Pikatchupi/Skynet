#!/usr/bin/env bash
# MEDIA01-F: comandos nativos ejecutados con PASS y DNS corregido.
set -Eeuo pipefail
[[ ${1:-} == --apply ]] || { echo "Uso: $0 --apply"; exit 2; }
[[ $(hostname -s) == prxsky1 ]]
pct exec 274 -- bash -s <<'CT'
set -Eeuo pipefail
[[ $(hostname -s) == skynet-agent ]]
H=/home/hermes/.hermes
VISION=http://skynet-media.pika.com.es:8080/v1
MODEL=/opt/modelos/lfm/LFM2.5-VL-3B-Q4_K_M.gguf
[[ $(getent ahostsv4 skynet-media.pika.com.es | awk '{print $1}' | sort -u) == 192.168.0.165 ]]
curl -fsS http://skynet-media.pika.com.es:8080/health
umask 077
cp -a "$H/config.yaml" "$H/config.yaml.pre-vision-$(date +%Y%m%d-%H%M%S)"
h() {
  runuser -u hermes -- env HOME=/home/hermes HERMES_HOME="$H" PATH=/home/hermes/.local/bin:/usr/local/bin:/usr/bin:/bin hermes "$@"
}
h config set auxiliary.vision.provider llamacpp
h config set auxiliary.vision.base_url "$VISION"
h config set auxiliary.vision.model "$MODEL"
h config set auxiliary.vision.timeout 120
h config set agent.image_input_mode text
for pair in "auxiliary.vision.provider llamacpp" "auxiliary.vision.base_url $VISION" "auxiliary.vision.model $MODEL" "auxiliary.vision.timeout 120" "agent.image_input_mode text"; do
  key=${pair%% *}; expected=${pair#* }
  [[ $(h config get "$key") == "$expected" ]]
done
systemctl restart hermes-gateway-7944f2ae.service
systemctl is-active hermes-gateway-7944f2ae.service
echo MEDIA01_F_DNS_OK
CT
