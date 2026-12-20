#!/opt/skynet/mineru/bin/python
"""Prepare a C04-G audit campaign from immutable conversion receipts."""
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path("/var/lib/skynet/knowledge")
CAT = ROOT / "intake/catalog.json"
CONV = ROOT / "conversions"
AUDITOR = Path(__file__).with_name("audit-volume.py")

def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

catalog = json.loads(CAT.read_text())
names = sys.argv[1:]
if not names or len(set(names)) != len(names):
    raise SystemExit("Specify distinct canonical PDF names")
rows = []
for name in names:
    matches = [(h, e) for h,e in catalog.items()
               if Path(e["destination"]).name == name]
    if len(matches) != 1:
        raise ValueError(f"Unknown or ambiguous document: {name}")
    h,e = matches[0]
    if e.get("status") == "excluded_by_operator":
        raise ValueError(f"Excluded document: {name}")
    parent = CONV / h
    r = json.loads((parent / "receipt.json").read_text())
    source = Path(e["staging"])
    archive = parent / r["artifact"]
    log = archive.with_name("parse.log")
    if (r["source_sha256"] != h or r["destination"] != e["destination"]
        or sha(source) != h or sha(archive) != r["zip_sha256"]
        or not log.is_file()):
        raise ValueError(f"Invalid receipt: {name}")
    rows.append((name, source, archive, log, r))

base = ROOT / "audits"
base.mkdir(exist_ok=True)
run = Path(tempfile.mkdtemp(prefix="campaign-", dir=base))
for d in ("library", "outputs", "logs"):
    (run / d).mkdir()
with (run / "results.tsv").open("w") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerow(["document", "pages", "rc", "seconds", "bytes", "status"])
    for name, source, archive, log, r in rows:
        stem = Path(name).stem
        (run / "library" / name).symlink_to(source)
        (run / "outputs" / (stem + ".zip")).symlink_to(archive)
        (run / "logs" / (stem + ".log")).symlink_to(log)
        w.writerow([name, r["pages"], 0, round(r["seconds"]),
                    archive.stat().st_size, "CONVERTED"])
subprocess.run([sys.executable, str(AUDITOR), str(run)], check=True)
out = Path((run / "latest-audit").read_text().strip())
errors = json.loads((out / "08-audit-errors.json").read_text())
summaries = json.loads((out / "02-summary.json").read_text())
print((out / "09-summary.tsv").read_text())
if errors or len(summaries) != len(rows):
    raise SystemExit(f"Audit execution incomplete: {errors}")
structural = True
for s in summaries:
    ok = all(s[k] for k in ("zip_ok", "middle_coverage_ok",
                             "structured_coverage_ok", "full_document"))
    structural = structural and ok
    print(s["document"], "STRUCTURAL", ok,
          "IDENTIFIERS", s["identifier_discrepancies"])
if not structural:
    raise SystemExit("Structural audit failed; no admission")
print("AUDIT_EXECUTION_OK; semantic review still pending")
