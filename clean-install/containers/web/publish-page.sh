#!/usr/bin/env bash
# WEB01 — Publicación de páginas en skynet-web (CT278).
# Se ejecuta desde CT274 (agente) como henry. No requiere sudo en el servidor.
#
# Uso:
#   publish-page.sh publish <slug> <directorio-construido> [--name "X"] [--description "Y"] [--capture <png>]
#   publish-page.sh remove  <slug>
#   publish-page.sh list
#
# Reglas:
#   - slug: [a-z0-9-], 1-40 chars, no empieza/termina en guion.
#   - Nunca sobrescribe un slug existente (salvo catálogo: upsert de metadatos).
#   - remove mueve el directorio a ~/.web01-trash (recuperable), no borra.
#   - El catálogo sites.json se valida como JSON antes de escribirlo.
set -euo pipefail

HOST="skynet-web"
ROOT="/srv/www"
SLUG_RE='^[a-z0-9][a-z0-9-]{0,38}[a-z0-9]$'
die() { echo "ERROR: $*" >&2; exit 2; }

require_slug() { [[ "$1" =~ $SLUG_RE ]] || die "slug inválido: '$1' (patrón: $SLUG_RE)"; }

verify_url() {
  local path="$1"
  curl -s -o /dev/null -w "%{http_code}" --max-time 15 --resolve "web.pika.com.es:443:192.168.0.198" "https://web.pika.com.es$path"
}

catalog_merge() {
  # stdin: JSON actual del catálogo; args: slug name description capture
  # El programa python va en -c (variable) para no consumir el stdin con un heredoc.
  local py
  py=$(cat <<'PY'
import json, sys, datetime
data = json.load(sys.stdin)
slug, name, desc, cap = sys.argv[1:5]
now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
sites = data.get("sites", []) if isinstance(data, dict) else []
for s in sites:
    if s.get("slug") == slug:
        if name: s["name"] = name
        if desc: s["description"] = desc
        if cap: s["capture"] = cap
        s["updated"] = now
        break
else:
    entry = {"slug": slug, "name": name or slug, "description": desc or "",
             "url": "/%s/" % slug, "created": now, "updated": now}
    if cap: entry["capture"] = cap
    sites.append(entry)
data = {"version": 1, "updated": now, "sites": sites}
json.dump(data, sys.stdout, ensure_ascii=False, indent=2)
PY
)
  python3 -c "$py" "$1" "$2" "$3" "$4"
}

catalog_write() {
  local tmp
  tmp=$(mktemp)
  cat > "$tmp"
  python3 -c 'import json,sys; json.load(sys.stdin)' < "$tmp" || { rm -f "$tmp"; die "catálogo resultante no es JSON válido"; }
  ssh "$HOST" "umask 022; cat > $ROOT/sites.json.new && mv $ROOT/sites.json.new $ROOT/sites.json && chmod 0644 $ROOT/sites.json" < "$tmp"
  rm -f "$tmp"
}

cmd_publish() {
  local slug="$1" dir="$2"; shift 2
  local name="" desc="" cap=""
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --name) name="$2"; shift 2 ;;
      --description) desc="$2"; shift 2 ;;
      --capture) cap="$2"; shift 2 ;;
      *) die "opción desconocida: $1" ;;
    esac
  done
  require_slug "$slug"
  [[ -d "$dir" ]] || die "directorio de construcción no existe: $dir"
  [[ -f "$dir/index.html" ]] || die "falta index.html en $dir"

  if ssh "$HOST" "test -e $ROOT/$slug"; then
    die "el slug '$slug' YA EXISTE en $ROOT/$slug — no se sobrescribe sin autorización explícita"
  fi

  rsync -a "$dir"/ "$HOST:$ROOT/$slug/"
  ssh "$HOST" "chown -R henry:skynet-operators $ROOT/$slug && find $ROOT/$slug -type d -exec chmod 2775 {} + && find $ROOT/$slug -type f -exec chmod 0644 {} +"

  local cap_rel=""
  if [[ -n "$cap" ]]; then
    [[ -f "$cap" ]] || die "captura no existe: $cap"
    rsync -a "$cap" "$HOST:$ROOT/captures/$slug.png"
    ssh "$HOST" "chown henry:skynet-operators $ROOT/captures/$slug.png && chmod 0644 $ROOT/captures/$slug.png"
    cap_rel="captures/$slug.png"
  fi

  ssh "$HOST" "cat $ROOT/sites.json" | catalog_merge "$slug" "$name" "$desc" "$cap_rel" | catalog_write

  local code
  code=$(verify_url "/$slug/")
  echo "PUBLICADO: https://web.pika.com.es/$slug/ (HTTP $code)"
  [[ "$code" == "200" ]] || die "verificación HTTP falló ($code)"
}

cmd_remove() {
  local slug="$1"; require_slug "$slug"
  ssh "$HOST" "test -e $ROOT/$slug" || die "el slug '$slug' no existe"
  ssh "$HOST" "mkdir -p ~/.web01-trash && mv $ROOT/$slug ~/.web01-trash/$slug-\$(date +%s)"
  ssh "$HOST" "test -e $ROOT/captures/$slug.png && mv $ROOT/captures/$slug.png ~/.web01-trash/$slug-cap-\$(date +%s).png || true"
  local py
  py=$(cat <<'PY'
import json, sys, datetime
data = json.load(sys.stdin)
slug = sys.argv[1]
now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
data["sites"] = [s for s in data.get("sites", []) if s.get("slug") != slug]
data["updated"] = now
json.dump(data, sys.stdout, ensure_ascii=False, indent=2)
PY
)
  ssh "$HOST" "cat $ROOT/sites.json" | python3 -c "$py" "$slug" | catalog_write
  echo "RETIRADO: '$slug' movido a ~/.web01-trash en $HOST; catálogo actualizado"
}

cmd_list() {
  ssh "$HOST" "cat $ROOT/sites.json" | python3 -c '
import json, sys
d = json.load(sys.stdin)
for s in d.get("sites", []):
    print("%-20s %s" % (s.get("slug"), s.get("name", "")))
if not d.get("sites"):
    print("(catálogo vacío)")
'
}

case "${1:-}" in
  publish) shift; cmd_publish "$@" ;;
  remove)  shift; cmd_remove "$@" ;;
  list)    cmd_list ;;
  *) echo "Uso: publish-page.sh {publish <slug> <dir> [--name X] [--description Y] [--capture png] | remove <slug> | list}" >&2; exit 2 ;;
esac