"""HS multi v1: native Haystack components, unchanged HS-A chunking."""
import argparse
import hashlib
import json
import os
import time
from pathlib import Path

from pypdf import PdfReader
from haystack import Document
from haystack.components.preprocessors import DocumentSplitter
from haystack.document_stores.types import DuplicatePolicy
from haystack_integrations.document_stores.opensearch import OpenSearchDocumentStore
from haystack_integrations.components.embedders.huggingface_api import HuggingFaceAPIDocumentEmbedder

ROOT = Path("/opt/haystack")
LIBRARY = ROOT / "library"
INDEX = "skynet-hs-multi-v1"
STATE = ROOT / "hs-multi-v1-state.json"
MANIFEST = ROOT / "hs-multi-v1-manifest.json"

def save_json(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    tmp.replace(path)

def inventory():
    rows = []
    hashes = set()
    for path in sorted(LIBRARY.glob("*.pdf")):
        fields = path.stem.split("_")
        if len(fields) not in (3, 4):
            raise ValueError(f"Invalid document name: {path.name}")
        product, version, kind = fields[:3]
        edition = fields[3] if len(fields) == 4 else ""
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest in hashes:
            raise ValueError(f"Duplicate SHA256: {path.name}")
        hashes.add(digest)
        pdf = PdfReader(path)
        rows.append(dict(file_name=path.name, product=product,
                         version=version, document_type=kind,
                         document_id=edition, sha256=digest,
                         page_count=len(pdf.pages),
                         title=str(pdf.metadata.title or "") if pdf.metadata else ""))
    if not rows:
        raise RuntimeError("Empty library")
    return rows

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--inventory-only", action="store_true")
    parser.add_argument("--limit", type=int, default=0,
                        help="Process only first N pending PDFs; zero means all.")
    args = parser.parse_args()
    if args.limit < 0:
        parser.error("--limit must be nonnegative")
    rows = inventory()
    print(f"Documents: {len(rows)} | Pages: {sum(r['page_count'] for r in rows)}", flush=True)
    if MANIFEST.exists() and json.loads(MANIFEST.read_text()) != rows:
        raise RuntimeError("Library changed; use a new versioned index/manifest")
    save_json(MANIFEST, rows)
    if args.inventory_only:
        for row in rows:
            print(f"{row['page_count']:5d} | {row['file_name']}", flush=True)
        return

    store = OpenSearchDocumentStore(
        hosts="http://127.0.0.1:9200", index=INDEX,
        embedding_dim=1024, use_ssl=False, verify_certs=False,
    )
    splitter = DocumentSplitter(split_by="word", split_length=300, split_overlap=50)
    embedder = HuggingFaceAPIDocumentEmbedder(
        api_type="text_embeddings_inference",
        api_params={"url": os.environ.get("TEI_URL", "http://192.168.0.169:6380")},
        token=None, batch_size=8,
    )
    state = json.loads(STATE.read_text()) if STATE.exists() else {}
    expected = sum(int(v["indexed"]) for v in state.values())
    actual = store.count_documents()
    if actual < expected:
        raise RuntimeError(f"Index smaller than checkpoint: {actual} < {expected}")
    if actual and not state:
        raise RuntimeError("Nonempty index without checkpoint; investigate before continuing")
    processed = 0
    for row in rows:
        name = row["file_name"]
        previous = state.get(name, {})
        if previous.get("complete"):
            print(f"SKIP completed: {name}", flush=True)
            continue
        if args.limit and processed >= args.limit:
            break
        start = time.monotonic()
        print(f"\n===== {name} =====", flush=True)
        reader = PdfReader(LIBRARY / name)
        pages = []
        for i, page in enumerate(reader.pages, 1):
            pages.append(page.extract_text() or "")
            if i % 100 == 0:
                print(f"Extracted pages: {i}", flush=True)
        if not any(p.strip() for p in pages):
            raise RuntimeError(f"No extracted text: {name}")
        empty = sum(not p.strip() for p in pages)
        doc = Document(content="\f".join(pages), meta=dict(row))
        chunks = splitter.run(documents=[doc])["documents"]
        print(f"Pages: {len(pages)} | Empty pages: {empty} | Chunks: {len(chunks)}", flush=True)
        offset = previous.get("indexed", 0)
        if previous and (previous["chunks"] != len(chunks) or previous["sha256"] != row["sha256"]):
            raise RuntimeError(f"Checkpoint mismatch: {name}")
        state[name] = dict(sha256=row["sha256"], chunks=len(chunks),
                           indexed=offset, complete=False, empty_pages=empty)
        save_json(STATE, state)
        for pos in range(offset, len(chunks), 32):
            batch = chunks[pos:pos + 32]
            embedded = embedder.run(documents=batch)["documents"]
            if len(embedded) != len(batch):
                raise RuntimeError("Embedding count mismatch")
            if any(d.embedding is None or len(d.embedding) != 1024 for d in embedded):
                raise RuntimeError("Missing or invalid embedding")
            written = store.write_documents(embedded, policy=DuplicatePolicy.OVERWRITE)
            if written != len(batch):
                raise RuntimeError(f"Write count mismatch: {written}/{len(batch)}")
            state[name]["indexed"] = pos + len(batch)
            save_json(STATE, state)
            print(f"Indexed: {pos+len(batch)}/{len(chunks)}", flush=True)
        state[name]["complete"] = True
        save_json(STATE, state)
        processed += 1
        print(f"Completed in {time.monotonic()-start:.1f}s", flush=True)
    expected = sum(v["indexed"] for v in state.values())
    actual = store.count_documents()
    print(f"Expected chunks: {expected} | OpenSearch count: {actual}", flush=True)
    if expected != actual:
        raise RuntimeError("Final count mismatch; check refresh or partial writes")
    complete = sum(bool(state.get(r["file_name"], {}).get("complete")) for r in rows)
    print(f"Completed documents: {complete}/{len(rows)}", flush=True)
    print("INDEXING COMPLETED" if complete == len(rows) else "LIMITED RUN COMPLETED", flush=True)

if __name__ == "__main__":
    main()
