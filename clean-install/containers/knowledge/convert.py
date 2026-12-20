#!/opt/skynet/mineru/bin/python
"""Native R05 conversion. Input: explicit names from verified intake catalogue."""
import argparse
import fcntl
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import zipfile
from datetime import datetime, timezone
from docvortex.schema import MiddleJson

ROOT = Path("/var/lib/skynet/knowledge")
CAT = ROOT / "intake/catalog.json"
OUT = ROOT / "conversions"
CONFIG = Path("/etc/skynet/knowledge/mineru-config.yaml")
CLI = "/opt/skynet/mineru/bin/mineru-kit"
EXPECTED = {"mineru": "4.4.6", "docvortex": "0.8.9", "onnxruntime": "1.32.0", "pillow": "13.0.0"}


def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def select(names):
    for package, version in EXPECTED.items():
        if importlib.metadata.version(package) != version:
            raise ValueError(f"{package}: expected {version}")
    cat = json.loads(CAT.read_text())
    selected = []
    for name in names:
        found = [(h, e) for h,e in cat.items() if Path(e["destination"]).name == name]
        if len(found) != 1:
            raise ValueError(f"Unknown or ambiguous name: {name}")
        h, e = found[0]
        if e.get("status") == "excluded_by_operator":
            print(f"SKIP excluded {name}", flush=True)
            continue
        dest = OUT / h
        receipt = dest / "receipt.json"
        if receipt.exists():
            r = json.loads(receipt.read_text())
            result = dest / r["artifact"]
            if r["source_sha256"] != h or r["config_sha256"] != sha(CONFIG) or r["versions"] != EXPECTED or sha(result) != r["zip_sha256"]:
                raise ValueError(f"Receipt inconsistent: {name}")
            print(f"SKIP converted {name}", flush=True)
            continue
        p = Path(e["staging"])
        if sha(p) != h:
            raise ValueError(f"Staging SHA mismatch: {p}")
        info = subprocess.check_output(["pdfinfo", str(p)], text=True, timeout=60)
        pages = next(int(x.split(":")[1]) for x in info.splitlines() if x.startswith("Pages:"))
        selected.append((h,e,p,pages))
        print(f"PENDING {pages:5d} pages {name}", flush=True)
    return selected


def convert(item):
    h,e,p,pages = item
    dest = OUT / h
    dest.mkdir(parents=True, exist_ok=True)
    attempt = dest / ("attempt-" + datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S-%f"))
    attempt.mkdir()
    result = attempt / "result.zip"
    log = attempt / "parse.log"
    print(f"START {p.name} pages={pages} log={log}", flush=True)
    start = time.monotonic()
    env = dict(os.environ, MINERU_CONFIG=str(CONFIG), MINERU_MODEL_ONNX_DEVICE="gpu",
               VK_DRIVER_FILES="/usr/share/vulkan/icd.d/nvidia_icd.json",
               PATH="/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin")
    limit = max(600, pages * 6)
    with log.open("wb") as f:
        subprocess.run(["timeout","--signal=TERM","--kill-after=15s",str(limit),CLI,"parse",str(p),
                        "--tier","advanced","--ocr-mode","txt","--pages","all","--format","zip","--output",str(result)],
                       env=env, stdout=f, stderr=subprocess.STDOUT, check=True)
    txt = log.read_text(errors="replace")
    if "kind=layout, providers=['WebGpuExecutionProvider'" not in txt:
        raise ValueError("Layout WebGPU not confirmed")
    with zipfile.ZipFile(result) as z:
        if z.testzip() is not None:
            raise ValueError("ZIP CRC failure")
        md = z.read("markdown.md")
        if not md.strip():
            raise ValueError("Empty Markdown")
        data = json.loads(z.read("middle_json.json"))
        if len(data["pages"]) != pages or not data.get("is_full_document"):
            raise ValueError("Page count/full document mismatch")
        obj = MiddleJson.from_dict(data)
        MiddleJson.from_dict(obj.to_dict(skip_defaults=True))
        json.loads(z.read("structured_content.json"))
    receipt = {"source_sha256": h, "destination": e["destination"], "pages": pages,
               "artifact": str(result.relative_to(dest)), "zip_sha256": sha(result),
               "config_sha256": sha(CONFIG), "versions": EXPECTED,
               "status": "converted_pending_audit", "seconds": round(time.monotonic()-start,2)}
    tmp = dest / "receipt.tmp"
    tmp.write_text(json.dumps(receipt, indent=2)+"\n")
    os.replace(tmp,dest/"receipt.json")
    print(f"CONVERTED {p.name} pages={pages} seconds={receipt['seconds']} ZIP={receipt['zip_sha256']}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", action="store_true")
    parser.add_argument("names", nargs="+")
    a=parser.parse_args()
    if len(set(a.names)) != len(a.names):
        parser.error("Duplicate requested names")
    os.umask(0o027)
    OUT.mkdir(exist_ok=True)
    with (OUT/".lock").open("a") as f:
        fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        items=select(a.names)
        print(f"PENDING_DOCS={len(items)} PAGES={sum(i[3] for i in items)}",flush=True)
        if a.plan or not items:
            return
        failures=0
        for item in items:
            try:
                convert(item)
            except Exception as error:
                failures+=1
                print(f"REVIEW {item[2].name}: {error}",file=sys.stderr,flush=True)
                # Stop on GPU or environment failure; do not loop through the batch.
                break
        if failures:
            sys.exit(1)


if __name__=="__main__":
    try:
        main()
    except Exception as error:
        print(f"CONVERSION ERROR: {error}",file=sys.stderr)
        sys.exit(1)
