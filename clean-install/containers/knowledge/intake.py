#!/usr/bin/env python3
"""Skynet intake: read-only scan/plan, explicit apply; no conversion or QMD writes."""
import argparse
import csv
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

LIB = Path("/srv/skynet/library")
DATA = Path("/var/lib/skynet/knowledge/intake")
HEX = re.compile(r"[0-9a-f]{64}")
COMP = re.compile(r"[a-z0-9][a-z0-9.-]*")
NAME = re.compile(r"[a-z0-9][a-z0-9._-]*\.pdf", re.I)


def digest(p):
    before = p.stat()
    if not stat.S_ISREG(before.st_mode) or p.is_symlink():
        raise ValueError(f"Not a regular file: {p}")
    with p.open("rb") as f:
        h = hashlib.file_digest(f, "sha256").hexdigest()
    after = p.stat()
    if (before.st_size, before.st_mtime_ns, before.st_ino) != (after.st_size, after.st_mtime_ns, after.st_ino):
        raise ValueError(f"File changed while reading: {p}")
    return h


def confined(root, rel):
    p = Path(rel)
    if p.is_absolute() or not p.parts or any(x in (".", "..") for x in p.parts):
        raise ValueError(f"Invalid relative path: {rel}")
    out = root / p
    if root.is_symlink() or any(q.is_symlink() for q in [out, *out.parents] if q == root or root in q.parents):
        raise ValueError(f"Symlink forbidden: {out}")
    return out


def check_mount():
    fs = subprocess.check_output(["findmnt", "-n", "-M", str(LIB), "-o", "FSTYPE"], text=True).strip()
    if fs not in ("nfs", "nfs4"):
        raise ValueError("NAS not mounted as NFS")
    for d in ("Entrada", "Biblioteca"):
        p = confined(LIB, d)
        if not p.is_dir():
            raise ValueError(f"Missing NAS directory: {p}")


def load_catalog():
    p = DATA / "catalog.json"
    return json.loads(p.read_text()) if p.exists() else {}


def save_catalog(cat):
    with tempfile.NamedTemporaryFile(mode="w", dir=DATA, delete=False) as f:
        tmp = Path(f.name)
        json.dump(cat, f, ensure_ascii=False, indent=2)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, DATA / "catalog.json")


def probe(argv):
    try:
        p = subprocess.run(argv, capture_output=True, text=True, errors="replace", timeout=60)
        return {"rc": p.returncode, "text": p.stdout[:12000], "warnings": p.stderr[:2000]}
    except subprocess.TimeoutExpired:
        return {"rc": 124, "text": "", "warnings": "timeout"}


def scan(cat):
    items = []
    for p in sorted((LIB / "Entrada").rglob("*")):
        if p.is_symlink():
            raise ValueError(f"Symlink in Entrada: {p}")
        if not p.is_file():
            continue
        if p.suffix.lower() != ".pdf":
            items.append({"source": str(p.relative_to(LIB / "Entrada")), "status": "unsupported_or_incomplete", "type": probe(["file", "-b", "--mime-type", str(p)])})
            continue
        h = digest(p)
        item = {"source": str(p.relative_to(LIB / "Entrada")), "sha256": h, "size": p.stat().st_size}
        if h in cat:
            item["known"] = cat[h]
        else:
            item["pdfinfo"] = probe(["pdfinfo", str(p)])
            item["cover"] = probe(["pdftotext", "-f", "1", "-l", "2", "-layout", str(p), "-"])
        items.append(item)
    print(json.dumps(items, ensure_ascii=False, indent=2))


def plan_rows(path, cat):
    rows = []
    groups = {}
    destinations = {}
    sources = set()
    with Path(path).open(newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            source, h, dest = r["source"], r["sha256"], r["destination"]
            if not HEX.fullmatch(h) or source in sources:
                raise ValueError(f"Bad hash or repeated source: {source}")
            sources.add(source)
            src = confined(LIB / "Entrada", source)
            dst = confined(LIB / "Biblioteca", dest)
            parts = Path(dest).parts
            if len(parts) not in (2, 3) or not all(COMP.fullmatch(x) for x in parts[:-1]) or not NAME.fullmatch(parts[-1]):
                raise ValueError(f"Invalid destination: {dest}")
            if len(Path(parts[-1]).stem.split("_")) < len(parts) or not parts[-1].startswith(parts[0] + "_") or (len(parts) == 3 and not parts[-1].startswith(parts[0] + "_" + parts[1] + "_")):
                raise ValueError(f"Product/version mismatch: {dest}")
            if src.suffix.lower() != ".pdf":
                raise ValueError(f"Not a PDF source: {source}")
            if groups.setdefault(h, dest) != dest or destinations.setdefault(dest, h) != h:
                raise ValueError(f"Conflicting mapping for {source}")
            if h in cat and cat[h].get("status") == "excluded_by_operator":
                raise ValueError(f"Explicitly excluded: {source}")
            if h in cat and cat[h]["destination"] != dest:
                raise ValueError(f"Catalog destination mismatch for {h}; review separately")
            stage = confined(DATA / "staging", h + "/" + dst.name)
            if dst.exists() and digest(dst) != h:
                raise ValueError(f"Destination conflict: {dst}")
            if stage.exists() and digest(stage) != h:
                raise ValueError(f"Staging conflict: {stage}")
            if src.exists():
                if digest(src) != h:
                    raise ValueError(f"Source changed: {src}")
            elif not (dst.exists() and stage.exists()):
                raise ValueError(f"Source missing: {src}")
            rows.append((r, src, dst, stage))
    if not rows:
        raise ValueError("Empty plan")
    print(f"PLAN OK: {len(rows)} entries; {len(groups)} unique; {len(rows)-len(groups)} duplicate copies")
    return rows


def stage_copy(src, stage, h):
    if stage.exists():
        if digest(stage) != h:
            raise ValueError(f"Staging conflict: {stage}")
        return
    stage.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=stage.parent, delete=False) as f:
        tmp = Path(f.name)
        try:
            with src.open("rb") as original:
                shutil.copyfileobj(original, f, 1024*1024)
            f.flush()
            os.fsync(f.fileno())
            if digest(tmp) != h:
                raise ValueError(f"Copy mismatch: {src}")
            os.link(tmp, stage)  # fail if destination already exists
        finally:
            tmp.unlink(missing_ok=True)


def apply(rows, cat):
    # First prefer sources already bearing the canonical name.
    rows.sort(key=lambda t: (t[1].name != t[2].name, str(t[1])))
    for r, src, dst, stage in rows:
        h = r["sha256"]
        if src.exists():
            if digest(src) != h:
                raise ValueError(f"Source changed: {src}")
            stage_copy(src, stage, h)
            dst.parent.mkdir(parents=True, exist_ok=True, mode=0o750)
            if not dst.exists():
                os.link(src, dst)  # same NAS dataset; no overwrite; abort if unsupported
            if digest(dst) != h or digest(src) != h:
                raise ValueError(f"Pre-unlink verification failed: {src}")
        else:
            if digest(dst) != h or digest(stage) != h:
                raise ValueError(f"Recovery verification failed: {src}")
        entry = cat.setdefault(h, {"destination": r["destination"], "source_names": [], "status": "archived_pending_conversion"})
        if r["source"] not in entry["source_names"]:
            entry["source_names"].append(r["source"])
        parts = Path(r["destination"]).parts
        fields = Path(parts[-1]).stem.split("_")
        version = parts[1] if len(parts) == 3 else None
        title_index = 2 if version else 1
        entry.update({"product": parts[0], "version": version, "document": fields[title_index], "edition": "_".join(fields[title_index+1:]) or None, "evidence": r.get("evidence", ""), "staging": str(stage), "updated": datetime.now(timezone.utc).isoformat()})
        # Durable catalogue before source removal. Rerun reconciles interruption.
        save_catalog(cat)
        if src.exists():
            src.unlink()
        print(f"ARCHIVED {r['source']} -> {r['destination']}", flush=True)


def exclude(h, reason, cat):
    if not HEX.fullmatch(h) or h not in cat or not reason.strip():
        raise ValueError("Exclude requires known SHA256 and explicit reason")
    e = cat[h]
    dest = confined(LIB / "Biblioteca", e["destination"])
    stage = confined(DATA / "staging", h + "/" + dest.name)
    if Path(e["staging"]) != stage:
        raise ValueError("Unexpected staging path")
    conversions = DATA.parent / "conversions"
    conversions.mkdir(exist_ok=True)
    with (conversions / ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if (conversions / h / "receipt.json").exists() or e["status"] not in ("archived_pending_conversion", "excluded_by_operator"):
            raise ValueError("Do not remove an accepted/converted source using this command")
        for p in (dest, stage):
            if p.exists():
                if digest(p) != h:
                    raise ValueError(f"Hash mismatch: {p}")
            elif e["status"] != "excluded_by_operator":
                raise ValueError(f"Expected source missing: {p}")
        e.update({"status": "excluded_by_operator", "exclude_reason": reason, "updated": datetime.now(timezone.utc).isoformat()})
        save_catalog(cat)
        for p in (dest, stage):
            if p.exists():
                if digest(p) != h:
                    raise ValueError(f"Hash changed: {p}")
                p.unlink()
        print(f"EXCLUDED {h} {e['destination']}; logs retained", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["scan", "plan", "apply", "exclude"])
    parser.add_argument("manifest", nargs="?")
    parser.add_argument("--reason", default="")
    args = parser.parse_args()
    if (args.action == "scan") != (args.manifest is None):
        parser.error("plan/apply require TSV; exclude requires SHA; scan takes none")
    os.umask(0o027)
    check_mount()
    DATA.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (DATA / ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        cat = load_catalog()
        if args.action == "scan":
            scan(cat)
            return
        if args.action == "exclude":
            exclude(args.manifest, args.reason, cat)
            return
        rows = plan_rows(args.manifest, cat)
        for r, src, dst, stage in rows:
            print(f"{r['source']} -> {r['destination']}")
        if args.action == "apply":
            apply(rows, cat)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as e:
        print(f"INTAKE ERROR: {e}", file=sys.stderr)
        sys.exit(1)
