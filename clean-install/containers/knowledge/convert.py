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


def select(names, nightly=False):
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
        if nightly and (dest / "review.json").exists():
            print(f"SKIP review {name}", flush=True)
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


def fits(item, deadline, now=None):
    if deadline is None:
        return True
    now = now or datetime.now(timezone.utc)
    remaining = (deadline - now).total_seconds()
    pages = item[3]
    if remaining <= 0 or (remaining <= 3600 and pages > 500) or (remaining <= 7200 and pages > 1000):
        return False
    # Historical C04G: 1.65-2.46 s/page. Estimate only; never interrupt
    # a normal running document to meet this soft cutoff.
    return remaining >= max(120, pages * 3 + 120)


def gpu_sane():
    env = dict(os.environ, VK_DRIVER_FILES="/usr/share/vulkan/icd.d/nvidia_icd.json",
               PATH="/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin")
    p = subprocess.run(["vulkaninfo", "--summary"], env=env, text=True,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=30)
    return (p.returncode == 0 and "PHYSICAL_DEVICE_TYPE_DISCRETE_GPU" in p.stdout
            and "NVIDIA GeForce RTX 4060 Ti" in p.stdout)


def mark_review(item, reason, attempts):
    dest = OUT / item[0]
    dest.mkdir(exist_ok=True)
    tmp = dest / "review.tmp"
    tmp.write_text(json.dumps({"source_sha256": item[0], "document": item[2].name,
                "status": "conversion_review", "reason": reason, "attempts": attempts,
                "timestamp": datetime.now(timezone.utc).isoformat()}, indent=2)+"\n")
    os.replace(tmp, dest / "review.json")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", action="store_true")
    parser.add_argument("--nightly", action="store_true")
    parser.add_argument("--deadline", help="ISO8601 soft cutoff with explicit timezone")
    parser.add_argument("names", nargs="*")
    a=parser.parse_args()
    if a.nightly != bool(a.deadline):
        parser.error("--nightly and --deadline must be supplied together")
    deadline = datetime.fromisoformat(a.deadline) if a.deadline else None
    if deadline is not None and deadline.utcoffset() is None:
        parser.error("Deadline must include timezone offset")
    if a.nightly and not a.names:
        cat = json.loads(CAT.read_text())
        a.names = [Path(e["destination"]).name for e in cat.values()]
    if not a.names or len(set(a.names)) != len(a.names):
        parser.error("Supply distinct names or --nightly")
    os.umask(0o027)
    OUT.mkdir(exist_ok=True)
    with (OUT/".lock").open("a") as f:
        fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        items=select(a.names, nightly=a.nightly)
        if a.nightly:
            items.sort(key=lambda i: (-i[3], i[2].name))
        eligible = [i for i in items if fits(i, deadline)]
        print(f"PENDING_DOCS={len(eligible)} PAGES={sum(i[3] for i in eligible)}",flush=True)
        if a.plan or not eligible:
            return
        failures=0
        consecutive=0
        completed=0
        for item in items:
            if not fits(item, deadline):
                print("DEFER window", item[2].name, item[3], flush=True)
                continue
            try:
                convert(item)
                completed+=1
                consecutive=0
                continue
            except subprocess.CalledProcessError as error:
                if not a.nightly:
                    raise
                # Only previously observed native exit signals qualify for
                # one bounded retry. Unexpected errors stop the GPU window.
                if error.returncode not in (-6, -11, 134, 139):
                    mark_review(item, repr(error), 1)
                    raise
                print("NATIVE_EXIT", item[2].name, error.returncode, flush=True)
                if not gpu_sane():
                    mark_review(item, repr(error)+"; Vulkan check failed", 1)
                    raise RuntimeError("GPU health check failed") from error
                reason=repr(error)
                attempts=1
                if fits(item, deadline):
                    print("RETRY_ONCE", item[2].name, flush=True)
                    attempts=2
                    try:
                        convert(item)
                        completed+=1
                        consecutive=0
                        continue
                    except subprocess.CalledProcessError as retry:
                        reason=repr(retry)
                        if retry.returncode not in (-6,-11,134,139) or not gpu_sane():
                            mark_review(item, reason, attempts)
                            raise
                    except Exception as retry:
                        mark_review(item, repr(retry), attempts)
                        raise
                mark_review(item, reason, attempts)
                failures+=1
                consecutive+=1
                print("REVIEW ISOLATED", item[2].name, flush=True)
                if consecutive >= 2:
                    raise RuntimeError("Consecutive native failures in different documents")
            except Exception:
                # Validation/configuration errors are not presumed local.
                raise
        print(f"NIGHTLY_SUMMARY converted={completed} review={failures}", flush=True)
        if failures:
            sys.exit(2)


if __name__=="__main__":
    try:
        main()
    except Exception as error:
        print(f"CONVERSION ERROR: {error}",file=sys.stderr)
        sys.exit(1)
