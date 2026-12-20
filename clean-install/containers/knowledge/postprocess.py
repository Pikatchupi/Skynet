#!/opt/skynet/mineru/bin/python
"""Run the historical P01/P02 native LLM phases on an audited campaign."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path("/var/lib/skynet/knowledge")
CAT = ROOT / "intake/catalog.json"
DRIVER = Path(__file__).with_name("postprocess_doc.py")

def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

if len(sys.argv) != 2:
    raise SystemExit("Usage: postprocess.py <audit-directory>")
audit = Path(sys.argv[1]).resolve()
if not audit.is_relative_to(ROOT / "audits"):
    raise ValueError("Expected local audit campaign")
for k in ("SKYNET_LLM_BASE_URL", "SKYNET_LLM_MODEL", "SKYNET_LLM_API_KEY"):
    if not os.environ.get(k):
        raise ValueError(f"Missing explicit {k}")
summaries = json.loads((audit / "02-summary.json").read_text())
errors = json.loads((audit / "08-audit-errors.json").read_text())
campaign = json.loads((audit / "01-campaign.json").read_text())
if errors or len(summaries) != len(campaign):
    raise ValueError("Incomplete audit")
cat = json.loads(CAT.read_text())
base = ROOT / "postprocess"
base.mkdir(exist_ok=True)
failed = False
for s in summaries:
    name = s["document"] + ".pdf"
    if not all(s[k] for k in ("zip_ok", "middle_coverage_ok",
                              "structured_coverage_ok", "full_document")):
        raise ValueError(f"Structural audit failed: {name}")
    matches = [(h,e) for h,e in cat.items()
               if Path(e["destination"]).name == name]
    if len(matches) != 1:
        raise ValueError(f"Unknown or ambiguous document: {name}")
    h,e = matches[0]
    if e.get("status") == "excluded_by_operator":
        raise ValueError(f"Excluded document: {name}")
    parent = ROOT / "conversions" / h
    r = json.loads((parent / "receipt.json").read_text())
    archive = parent / r["artifact"]
    if (r["source_sha256"] != h or sha(Path(e["staging"])) != h
        or sha(archive) != r["zip_sha256"]
        or (audit.parent / "outputs" / (s["document"] + ".zip")).resolve() != archive.resolve()
        or r["pages"] != s["pages"]):
        raise ValueError(f"Receipt/audit mismatch: {name}")
    dest = base / h
    dest.mkdir(exist_ok=True)
    attempt = Path(tempfile.mkdtemp(prefix="attempt-", dir=dest))
    print("START", name, attempt, flush=True)
    try:
        with (attempt / "postprocess.log").open("w") as log:
            subprocess.run([sys.executable, "-u", str(DRIVER), str(archive), str(attempt)],
                           stdout=log, stderr=subprocess.STDOUT,
                           check=True, timeout=max(900, r["pages"] * 15))
        report = json.loads((attempt / "report.json").read_text())
        ok = (report["status"] == "OK" and report["only_heading_levels_changed"]
              and report["baseline_matches_zip_md"] and report["pages"] == r["pages"]
              and report["source"]["zip_sha256"] == r["zip_sha256"]
              and sha(archive) == r["zip_sha256"])
        result = {"source_sha256": h, "zip_sha256": r["zip_sha256"],
                  "audit": str(audit), "status": "postprocessed_pending_review" if ok else "review",
                  "enhanced_md_sha256": sha(attempt / "enhanced.md"),
                  "enhanced_json_sha256": sha(attempt / "enhanced.json")}
        (attempt / "assessment.json").write_text(json.dumps(result, indent=2)+"\n")
        print(name, result["status"], json.dumps(report, ensure_ascii=False), flush=True)
        if not ok:
            failed = True
    except Exception as exc:
        failed = True
        print("REVIEW", name, repr(exc), flush=True)
        continue
if failed:
    raise SystemExit("One or more documents require review; no automatic admission")
print("POSTPROCESS_EXECUTION_OK; semantic review still pending")
