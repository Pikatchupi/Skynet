#!/opt/skynet/mineru/bin/python
"""Build a review-only K18-compatible corpus from exact C05 native renders."""
import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path
from docvortex.schema import MiddleJson
from mineru.render.markdown import render_markdown

ROOT = Path("/var/lib/skynet/knowledge")
def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()
def dump(p, v):
    p.write_text(json.dumps(v, ensure_ascii=False, indent=2)+"\n")
def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()

args = sys.argv[1:]
fallbacks = bool(args and args[0] == "--review-fallbacks")
if fallbacks:
    args = args[1:]
if len(args) < 2:
    raise SystemExit("Usage: prepare-qmd.py [--review-fallbacks] <new-pilot-dir> <postprocess-attempt> ...")
out = Path(args[0]).resolve()
if out.parent != ROOT / "qmd" or not out.name.startswith("pilot-") or out.exists():
    raise ValueError("Expected new isolated pilot directory")
out.mkdir()
sources = out / "sources"
sources.mkdir()
(out / "config").mkdir()
cat = json.loads((ROOT / "intake/catalog.json").read_text())
adapter = out / "processor.mjs"
adapter.write_text("""let input = '';
for await (const chunk of process.stdin) input += chunk;
const request = JSON.parse(input);
if (request.version !== 1) throw Error('Unsupported request version');
const bundle = JSON.parse(Buffer.from(request.source.contentBase64, 'base64').toString('utf8'));
if (!Array.isArray(bundle.documents)) throw Error('Missing records');
process.stdout.write(JSON.stringify({version: 1, documents: bundle.documents}));
""")
collections = {}
manifest = []
selection = []
seen = set()
for arg in args[1:]:
    attempt = Path(arg).resolve()
    if attempt.parent.parent != ROOT / "postprocess":
        raise ValueError("Not a postprocess attempt")
    h = attempt.parent.name
    if h in seen:
        raise ValueError("Duplicate source")
    seen.add(h)
    e = cat[h]
    a = json.loads((attempt / "assessment.json").read_text())
    if (e.get("status") == "excluded_by_operator" or a["source_sha256"] != h
        or a["status"] not in (("postprocessed_pending_review", "review") if fallbacks else ("postprocessed_pending_review",))
        or sha(attempt / "enhanced.json") != a["enhanced_json_sha256"]
        or sha(attempt / "enhanced.md") != a["enhanced_md_sha256"]
        or sha(Path(e["staging"])) != h):
        raise ValueError(f"Unverified attempt {attempt}")
    name = Path(e["destination"]).name
    product, version = e["product"], e["version"]
    col = re.sub(r"[^a-z0-9-]+", "-", f"{product}-{version}".lower()).strip("-")
    directory = sources / col
    directory.mkdir(exist_ok=True)
    collections[col] = {"path": str(directory), "pattern": "**/*.json",
                        "processor": {"command": ["/usr/local/bin/node", str(adapter)],
                                      "version": "k18-mineru-c05-v1", "timeoutMs": 10000}}
    # C05B precedent: retain cells-only output if native title leveling
    # fails. For failed cell merges, an explicit REVIEW-only baseline
    # fallback is allowed for retrieval evaluation, not automatic admission.
    stage = "enhanced"
    reason = "F2 objective checks passed; semantic review pending"
    md_path = attempt / "enhanced.md"
    json_path = attempt / "enhanced.json"
    md_raw, json_raw = md_path.read_bytes(), json_path.read_bytes()
    if fallbacks:
        receipt = json.loads((ROOT / "conversions" / h / "receipt.json").read_text())
        archive = ROOT / "conversions" / h / receipt["artifact"]
        report = json.loads((attempt / "report.json").read_text())
        if not (receipt["source_sha256"] == h
                and receipt["zip_sha256"] == a["zip_sha256"] == report["source"]["zip_sha256"] == sha(archive)
                and report["pages"] == receipt["pages"]
                and all(report.get(k) is True for k in (
                    "source_unchanged", "baseline_matches_zip_md", "cells_reload_ok",
                    "roundtrip_ok", "only_heading_levels_changed"))):
            raise ValueError(f"Unverified fallback prerequisites: {name}")
        mf, tf = report["merge"]["failed"], report["titles"]["failed"]
        if a["status"] == "review":
            if report["status"] != "REVIEW" or not (mf or tf):
                raise ValueError(f"Non-F2 review requires separate handling: {name}")
            if mf:
                stage = "baseline"
                reason = "REVIEW: failed cell merge; untouched F1 baseline for isolated retrieval only"
                md_path = attempt / "baseline.md"
                with zipfile.ZipFile(archive) as z:
                    member = report["source"]["zip_md_member"]
                    md_raw = z.read(member)
                    json_raw = z.read("middle_json.json")
                if md_raw != md_path.read_bytes():
                    raise ValueError(f"Baseline differs from original ZIP: {name}")
                json_path = archive
            else:
                stage = "merged"
                reason = "REVIEW: title failure only; C05B cells-only fallback"
                md_path, json_path = attempt / "merged.md", attempt / "merged.json"
                md_raw, json_raw = md_path.read_bytes(), json_path.read_bytes()
                strip_levels = lambda md: [re.sub(r"^#{1,9}\s*", "", l) for l in md.decode().splitlines()]
                if strip_levels(md_raw) != strip_levels((attempt / "enhanced.md").read_bytes()):
                    raise ValueError(f"Cells-only text differs from verified enhanced text: {name}")
        elif report["status"] != "OK" or mf or tf:
            raise ValueError(f"Inconsistent F2 status: {name}")
        selection.append(dict(source=name, source_sha256=h, f2_status=a["status"],
                              stage=stage, reason=reason, merge_failed=mf,
                              title_failed=tf, md_path=str(md_path),
                              json_path=str(json_path),
                              json_zip_member="middle_json.json" if stage == "baseline" else None,
                              md_sha256=hashlib.sha256(md_raw).hexdigest(),
                              json_sha256=hashlib.sha256(json_raw).hexdigest(),
                              zip_sha256=receipt["zip_sha256"], attempt=str(attempt)))
    data = json.loads(json_raw)
    chosen_md = md_raw.decode().strip()
    if fallbacks:
        if [p["page_idx"] for p in data["pages"]] != list(range(receipt["pages"])):
            raise ValueError(f"Page inventory mismatch: {name}")
        if render_markdown(MiddleJson.from_dict(data)).strip() != chosen_md:
            raise ValueError(f"Selected native render mismatch: {name}")
    groups, current = [], []
    for page in data["pages"]:
        for block in page.get("blocks", []):
            if block["type"] == "paragraph_title" and current:
                groups.append(current)
                current = []
            current.append((page["page_idx"], block))
    if current:
        groups.append(current)
    parts, records, trail = [], [], []
    for i, group in enumerate(groups):
        pages = {}
        for idx, block in group:
            pages.setdefault(idx, []).append(block)
        section = dict(data)
        section["is_full_document"] = False
        section["pages"] = [{"page_idx": idx, "blocks": blocks}
                            for idx, blocks in pages.items()]
        md = render_markdown(MiddleJson.from_dict(section)).strip()
        if not md:
            continue
        parts.append(md)
        first, last = min(pages), max(pages)
        first_block = group[0][1]
        heading = re.match(r"^(#{1,9})\s+([^\n]+)", md)
        if first_block["type"] == "paragraph_title" and heading:
            level = int(first_block.get("level", len(heading[1])))
            while trail and trail[-1][0] >= level:
                trail.pop()
            trail.append((level, heading[2]))
        path = " > ".join(t for _,t in trail)
        key = f"doc-{h[:24]}-{i:06d}.md"
        metadata = dict(source=name, product=product, version=version,
                        source_sha256=h, pdf_index_start=first, pdf_index_end=last,
                        section=path, quality_status="pilot_pending_semantic_review")
        if fallbacks:
            metadata["artifact_stage"] = stage
            metadata["f2_status"] = a["status"]
        front = "---\nqmd:\n  metadata:\n" + "".join(
            "    "+k+": "+json.dumps(v, ensure_ascii=False)+"\n"
            for k,v in metadata.items()) + "---\n\n"
        body = front+md+"\n"
        records.append(dict(key=key, markdown=body))
        manifest.append(dict(key=key, collection=col, sha256=digest(body.strip()),
                             metadata=metadata, artifact=str(attempt)))
    if "\n\n".join(parts) != chosen_md:
        raise ValueError(f"Native reconstruction mismatch: {name}")
    shard, serial = [], 0
    size = 64
    def flush():
        global serial, size
        if not shard:
            return
        serial += 1
        raw = json.dumps({"documents": shard}, ensure_ascii=False).encode()
        if len(raw) >= 8*1024*1024 or len(shard) > 500:
            raise ValueError("Processor bound exceeded")
        (directory / f"{h[:24]}-{serial:04d}.json").write_bytes(raw)
        shard.clear()
        size = 64
    for r in records:
        n = len(json.dumps(r, ensure_ascii=False).encode())+2
        if n >= 8*1024*1024-64:
            raise ValueError("Oversized record requires review")
        if len(shard) >= 500 or size+n >= 8*1024*1024:
            flush()
        shard.append(r)
        size += n
    flush()
    print(name, stage, "sections", len(records), "bundles", serial, "EXACT", flush=True)
dump(out / "config/index.yml", {"collections": collections})
dump(out / "manifest.json", manifest)
if fallbacks:
    dump(out / "selection.json", selection)
print("PILOT_CORPUS_READY", len(manifest), "records", out, flush=True)
