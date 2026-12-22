#!/bin/bash
set -Eeuo pipefail

CT="${1:-257}"
DIR="$(cd "$(dirname "$0")" && pwd)"

cd "$DIR"
sha256sum -c SHA256SUMS

BASE="$(pct exec "$CT" -- \
    /opt/open-webui-venv/bin/python -c \
    'import importlib.util; print(importlib.util.find_spec("open_webui").submodule_search_locations[0])')"

for SUBDIR in static frontend/static; do
    for FILE in loader.js skynet-splash.gif skynet-avatar.png; do
        pct push "$CT" "$DIR/$FILE" \
            "$BASE/$SUBDIR/$FILE" --perms 0644
    done
done

echo "===== SKYNET CAPYBARA ONLINE ====="
