#!/bin/bash
# 2026-12-23: repeat the validated K18/CT270 native indexing workflow
# with the existing F2 results, in an isolated REVIEW-only index.
set -Eeuo pipefail
umask 077
ROOT=/var/lib/skynet/knowledge
PY=/opt/skynet/mineru/bin/python
DRIVER="$(dirname "$(realpath "$0")")/prepare-qmd.py"
PREV="$ROOT/qmd/pilot-20261223-063822"
OUT="$ROOT/qmd/pilot-review-$(date -u +%Y%m%d-%H%M%S)"
test -f "$PREV/manifest.json"
test -f "$DRIVER"
test ! -e "$OUT"
PLAN="$(mktemp /root/skynet-qmd-review-plan-XXXXXX)"
# Verify campaign identity. Never automatically replace either R05 HTML book.
"$PY" - "$PREV" > "$PLAN" <<'PY'
import json, sys
from pathlib import Path
from collections import Counter
root = Path("/var/lib/skynet/knowledge")
old = Path(sys.argv[1])
rows = json.loads((old / "manifest.json").read_text())
assert len(rows) == 29871
prior = {}
for r in rows:
    h = r["metadata"]["source_sha256"]
    p = Path(r["artifact"])
    assert prior.setdefault(h,p) == p
assert len(prior) == 25
html = {
    "oracle-fmw_12.2.1.3.0_soa-wlst-reference_E96877-03.pdf":
        "cdd55b71d00d1d39b779c11ed4abad1a18e8ef4c0b84f5d641a0c88a289a64de",
    "oracle-db_11.2_data-guard-concepts-and-administration_E41134-03.pdf":
        "21ad318fb4a0bfec3f99652b794bc6804ef03fd0d000d2a34577a56cb25f0064",
}
cat = json.loads((root / "intake/catalog.json").read_text())
counts = Counter()
paths = []
for h,e in sorted(cat.items(), key=lambda x:x[1]["destination"]):
    if e.get("status") == "excluded_by_operator":
        continue
    name = Path(e["destination"]).name
    receipt = root / "conversions" / h / "receipt.json"
    if not receipt.is_file():
        continue
    if name in html:
        assert h == html[name] and h in prior
        counts["html"] += 1
        print("HTML_R05_RESERVED", name, file=sys.stderr)
        continue
    if h in prior:
        attempt = prior[h]
    else:
        assessments = list((root/"postprocess"/h).glob("attempt-*/assessment.json"))
        assert assessments, name
        attempt = max(assessments, key=lambda x:x.stat().st_mtime_ns).parent
    a = json.loads((attempt / "assessment.json").read_text())
    r = json.loads((attempt / "report.json").read_text())
    assert a["source_sha256"] == h
    if h in prior:
        assert a["status"] == "postprocessed_pending_review"
        stage = "enhanced"
    else:
        assert a["status"] == "review"
        assert r["merge"]["failed"] or r["titles"]["failed"]
        stage = "baseline" if r["merge"]["failed"] else "merged"
    counts[stage] += 1
    paths.append(attempt)
    print("SELECT", stage, name, file=sys.stderr)
assert counts == {"enhanced":23,"merged":15,"baseline":4,"html":2}, counts
assert len(paths)==42 and len(set(paths))==42
print("SELECTION_PLAN_OK", dict(counts), file=sys.stderr)
for path in paths:
    print(path)
PY
mapfile -t ATTEMPTS < "$PLAN"
test "${#ATTEMPTS[@]}" -eq 42
"$PY" "$DRIVER" --review-fallbacks "$OUT" "${ATTEMPTS[@]}"
cp "$PLAN" "$OUT/attempts.txt"
printf '%s\n' "$OUT" > /root/skynet-qmd-review-current
# Use exactly the installed CT270 config/model pins; isolate index and config.
chown -R skynet-qmd:skynet-qmd "$OUT"
set -a
. /etc/skynet/knowledge/qmd.env
set +a
export INDEX_PATH="$OUT/index.sqlite"
export QMD_CONFIG_DIR="$OUT/config"
export XDG_CONFIG_HOME="$OUT/config"
export QMD_FORCE_CPU=1
unset QMD_LLAMA_GPU
test ! -e "$INDEX_PATH"
NODE=/usr/local/bin/node
CLI=/opt/skynet/qmd/app/node_modules/@tobilu/qmd/dist/cli/qmd.js
test -x "$NODE"
test -f "$CLI"
cd "$OUT"
qmd() { runuser -u skynet-qmd -- "$NODE" "$CLI" "$@"; }
echo "===== QMD UPDATE (ISOLATED) ====="
qmd update
qmd status | tee "$OUT/status-lexical.txt"
# K18 exact body/collection/hash and SQLite integrity contract.
"$PY" - "$OUT" <<'PY'
import json, sqlite3, hashlib, sys
from pathlib import Path
from collections import Counter
p=Path(sys.argv[1])
rows=json.loads((p/"manifest.json").read_text())
selections=json.loads((p/"selection.json").read_text())
assert len(selections)==42
assert Counter(s["stage"] for s in selections)=={"enhanced":23,"merged":15,"baseline":4}
expected={r["key"]:(r["collection"],r["sha256"]) for r in rows}
assert len(expected)==len(rows)
got={}
with sqlite3.connect((p/"index.sqlite").as_uri()+"?mode=ro",uri=True) as db:
    for path,col,body in db.execute("SELECT d.path,d.collection,c.doc FROM documents d JOIN content c ON c.hash=d.hash WHERE d.active=1"):
        key=Path(path).name
        assert key not in got, key
        got[key]=(col,hashlib.sha256(body.strip().encode()).hexdigest())
    assert db.execute("PRAGMA quick_check").fetchall()==[("ok",)]
assert got==expected, (len(got),len(expected),sum(expected.get(k)!=v for k,v in got.items()))
print("QMD_LEXICAL_INTEGRITY_OK", len(got), "records")
PY
echo "===== EMBEDDINGS NATIVOS CPU ====="
qmd embed --timeout 120
qmd status | tee "$OUT/status-embedded.txt"
"$PY" - "$OUT" <<'PY'
import json, re, sys
from pathlib import Path
p=Path(sys.argv[1])
n=len(json.loads((p/"manifest.json").read_text()))
status=(p/"status-embedded.txt").read_text()
m=re.search(r"Total:\s+([0-9,]+)\s+files indexed",status)
v=re.search(r"Vectors:\s+([1-9][0-9,]*) embedded",status)
assert m and int(m[1].replace(",",""))==n,status
assert v and "Pending:" not in status,status
print("QMD_REVIEW_INDEX_EMBEDDED",n,"records",v[1],"vectors")
PY
echo "CORPUS=$OUT"
echo "REVIEW ONLY: no production changes; HTML R05 reserved; semantic acceptance still pending."
