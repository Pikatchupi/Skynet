#!/usr/bin/env python3
"""AR17: native Haystack offline passage retrieval on frozen AR10; no LLM."""
import json
import re
import runpy
import tempfile
from pathlib import Path
from time import monotonic
from haystack import Document
from haystack.components.preprocessors import DocumentSplitter
from haystack.components.retrievers.in_memory import InMemoryBM25Retriever
from haystack.document_stores.in_memory import InMemoryDocumentStore

ROOT = Path(__file__).resolve().parent
S = runpy.run_path(str(ROOT / "ar16-passage-selection.py"))
BASE = Path("/tmp/skynet-ar08-nw5ow5wk")
request = json.loads((BASE / "synthesis-request.json").read_text())
catalog = json.loads((BASE / "catalog.json").read_text())
text = request["messages"][-1]["content"]
m = S["MARKERS"]
question, rest = text.split(m[0], 1)
initial, rest = rest.split(m[1], 1)
historical, rest = rest.split(m[2], 1)
checks, additional = rest.split(m[3], 1)
windows = {}
for section in (initial, historical, additional):
    for block in S["BOUNDARY"].split(section):
        if not block.strip():
            continue
        block = block.lstrip()
        match = S["HEADER"].match(block)
        assert match
        sid = match[1]
        assert sid not in windows
        windows[sid] = block.split("\n", 2)[2].strip()
assert set(windows) == set(catalog)
cases = json.loads(Path("/tmp/skynet-ar14-nli-f_jcwpku/cases.json").read_text())
# Directed control: query identifies a topic, never includes the expected fact.
queries = [
    ("U01", "UNDO_TABLESPACE default behavior when omitted", "O01"),
    ("R01", "ROLLBACK_SEGMENTS default value", "O02"),
    ("S01", "UNDO_TABLESPACE startup behavior when specified", "O01"),
]
# Reference passages are used only for evaluation, never for retrieval.
targets = {c["id"]: c for c in cases}
out = Path(tempfile.mkdtemp(prefix="skynet-ar17-"))
print("RESULTS:", out, flush=True)
print("WINDOWS:", len(windows), flush=True)
profiles = [
    ("L12", "line", 12, 6),
    ("L24", "line", 24, 12),
    ("W100", "word", 100, 50),
    ("W180", "word", 180, 90),
]
# Preserve technical identifiers as one token (case normalization native to store).
# This is an in-memory approximation, not the OpenSearch analyzer itself.
token_pattern = r"(?u)\b[\w]+(?:[$./+#-][\w]+)*\b"
rows = []
def norm(s):
    return " ".join(s.split())
for name, unit, length, overlap in profiles:
    splitter = DocumentSplitter(split_by=unit, split_length=length, split_overlap=overlap)
    documents = [Document(id=sid, content=body, meta={"window":sid, "group":sid.split("-")[0]})
                 for sid,body in windows.items()]
    chunks = splitter.run(documents=documents)["documents"]
    # Recover original text by exact matching, not reconstructed splitter output.
    valid = []
    for d in chunks:
        sid = d.meta["window"]
        span = S["literal_span"](windows[sid], d.content)
        if span is None:
            continue
        valid.append(Document(id=d.id, content=span["text"],
                              meta={"window":sid, "group":d.meta["group"], "start":span["start"],"end":span["end"]}))
    store = InMemoryDocumentStore(bm25_tokenization_regex=token_pattern)
    store.write_documents(valid)
    retriever = InMemoryBM25Retriever(document_store=store)
    print("\nPROFILE", name, "CHUNKS:", len(chunks), "LITERAL:", len(valid), flush=True)
    for cid, query, group in queries:
        started = monotonic()
        hits = retriever.run(query=query, filters={"field":"meta.group","operator":"==","value":group}, top_k=10)["documents"]
        elapsed = round((monotonic()-started)*1000,3)
        target = targets[cid]
        exact_ranks = [i for i,d in enumerate(hits,1) if norm(target["premise"]) in norm(d.content)]
        rows.append({"profile":name,"case":cid,"query":query,"ms":elapsed,
                     "exact_ranks":exact_ranks,
                     "hits":[{"source":d.meta["window"],"file":catalog[d.meta["window"]]["file"],
                              "pages":catalog[d.meta["window"]]["pages"],"score":d.score,
                              "start":d.meta["start"],"end":d.meta["end"],"text":d.content} for d in hits]})
        print(cid, "EXACT TARGET RANKS:",exact_ranks,"MS:",elapsed,flush=True)
        for i,d in enumerate(hits[:3],1):
            print("TOP",i,d.meta["window"],"SCORE:",d.score,"\n"+d.content+"\n",flush=True)
        (out/"results.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2))
    del retriever,store
print("\n===== SUMMARY =====")
for name,*_ in profiles:
    rr=[r for r in rows if r["profile"]==name]
    print(name, "TOP1:",sum(1 in r["exact_ranks"] for r in rr),
          "TOP3:",sum(any(k<=3 for k in r["exact_ranks"]) for r in rr),
          "TOP10:",sum(bool(r["exact_ranks"]) for r in rr),"/",len(rr))
print("RESULTS:",out,flush=True)
