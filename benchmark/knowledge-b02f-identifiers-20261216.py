#!/usr/bin/env python3
"""B02-F: native Advanced extraction regression on six verified historical identifiers.
Read-only originals, isolated output. Presence is a screen, not table fidelity.
Run CT255 in maintenance, GPU free; no service lifecycle changes.
"""
import hashlib, json, os, re, subprocess, time
from pathlib import Path
ROOT=Path("/opt/haystack")
BASE=ROOT/"experiments/qmd-structure/k24-converters"
PLAN=ROOT/"benchmark/identifier-repair-plan-v1.json"
CONFIG=BASE/"k25-batch-20261214-182102/mineru-config.yaml"
CLI=BASE/"mineru/bin/mineru-kit"
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
plan=json.loads(PLAN.read_text())
assert len(plan["documents"])==6
out=BASE/time.strftime("b02f-%Y%m%d-%H%M%S")
out.mkdir()
env=dict(os.environ,MINERU_CONFIG=str(CONFIG),MINERU_MODEL_ONNX_DEVICE="gpu",VK_DRIVER_FILES="/usr/share/vulkan/icd.d/nvidia_icd.json")
report={"plan_sha256":sha(PLAN),"config_sha256":sha(CONFIG),"entries":sum(len(d["edits"]) for d in plan["documents"]),"physical_edits":sum(e["count"] for d in plan["documents"] for e in d["edits"]),"cases":[]}
(out/"mineru-config.yaml").write_bytes(CONFIG.read_bytes())
def save():
    (out/"results.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n")
print("OUT",out,flush=True)
for i,d in enumerate(plan["documents"],1):
    pdf=ROOT/"library"/d["file"]
    assert sha(pdf)==d["sha256"],pdf
    e=d["edits"][0]
    page=int(e["page"]) # historical geometry enumerates physical pages from 1
    target=e["replacement"]
    md=out/f"{i:02d}.md"
    cmd=[str(CLI),"parse",str(pdf),"--pages",str(page),"--tier","advanced","--format","markdown","--ocr-mode","txt","--output",str(md)]
    start=time.monotonic()
    with (out/f"{i:02d}.log").open("w") as log:
        proc=subprocess.run(cmd,env=env,stdout=log,stderr=subprocess.STDOUT)
    assert sha(pdf)==d["sha256"]
    row={"file":d["file"],"source_sha256":d["sha256"],"physical_page":page,"expected":target,"command":cmd,"rc":proc.returncode,"seconds":round(time.monotonic()-start,3)}
    if proc.returncode==0 and md.is_file():
        raw=md.read_text()
        normalized=re.sub(r"\\([\x21-\x2f\x3a-\x40\x5b-\x60\x7b-\x7e])",r"\1",raw)
        pattern=r"(?<![A-Za-z0-9_$#])"+re.escape(target)+r"(?![A-Za-z0-9_$#])"
        hits=[line for line in normalized.splitlines() if re.search(pattern,line)]
        row.update(output_sha256=sha(md),exact_hits=len(hits),evidence=hits[:3],status="EXACT_PRESENT" if hits else "REVIEW")
    else:
        row["status"]="ERROR"
    report["cases"].append(row)
    save()
    print(json.dumps(row,ensure_ascii=False),flush=True)
    if row["status"]=="ERROR":
        raise SystemExit("Native conversion failed; inspect log")
print("SCREEN",sum(r["status"]=="EXACT_PRESENT" for r in report["cases"]),"/",len(report["cases"]),flush=True)
print("FIN B02-F",out,flush=True)
