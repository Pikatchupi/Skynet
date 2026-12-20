#!/opt/skynet/mineru/bin/python
"""Build a review-only K18-compatible corpus from exact C05 native renders."""
import hashlib
import json
import re
import sys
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

if len(sys.argv) < 3:
    raise SystemExit("Usage: prepare-qmd.py <new-pilot-dir> <postprocess-attempt> ...")
out = Path(sys.argv[1]).resolve()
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
seen = set()
for arg in sys.argv[2:]:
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
        or a["status"] != "postprocessed_pending_review"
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
    data = json.loads((attempt / "enhanced.json").read_text())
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
        front = "---\nqmd:\n  metadata:\n" + "".join(
            "    "+k+": "+json.dumps(v, ensure_ascii=False)+"\n"
            for k,v in metadata.items()) + "---\n\n"
        body = front+md+"\n"
        records.append(dict(key=key, markdown=body))
        manifest.append(dict(key=key, collection=col, sha256=digest(body.strip()),
                             metadata=metadata, artifact=str(attempt)))
    if "\n\n".join(parts) != (attempt / "enhanced.md").read_text().strip():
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
    print(name, "sections", len(records), "bundles", serial, "EXACT", flush=True)
dump(out / "config/index.yml", {"collections": collections})
dump(out / "manifest.json", manifest)
print("PILOT_CORPUS_READY", len(manifest), "records", out, flush=True)
