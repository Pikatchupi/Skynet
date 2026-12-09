#!/usr/bin/env python3
"""AR17: native Haystack offline passage retrieval on frozen AR10; no LLM."""
import argparse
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

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--research-plan", action="store_true", help="Screen archived AR09 research checks with L24 only")
parser.add_argument("--protect-anchors", action="store_true", help="Reuse MCP exact-anchor protection")
args = parser.parse_args()
ROOT = Path(__file__).resolve().parent
S = runpy.run_path(str(ROOT / "ar16-passage-selection.py"))
if args.protect_anchors:
    R = runpy.run_path(str(ROOT.parent / "skynet-agent-v1/search_knowledge/pipeline_wrapper.py"))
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
if args.research_plan:
    decision = json.loads(json.loads(Path("/tmp/skynet-ar09-8rgos0nv/D-response.json").read_text())["choices"][0]["message"]["content"])
    assert len(decision["checks"]) == 6 and len(decision["searches"]) == 2
    # Keep autonomous check wording, remove suggested source IDs (not proof).
    queries = [(f"C{i:02d}", re.sub(r"\s*\[[^\]]+\]", "", check), None)
               for i, check in enumerate(decision["checks"], 1)]
    queries += [(f"A{i:02d}", query, None) for i, query in enumerate(decision["searches"], 1)]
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
if args.research_plan:
    profiles = [p for p in profiles if p[0] == "L24"]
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
        kwargs = {"query":query,"top_k":10}
        if group is not None:
            kwargs["filters"] = {"field":"meta.group","operator":"==","value":group}
        hits = retriever.run(**kwargs)["documents"]
        anchor_report = {}
        if args.protect_anchors:
            pool = {}
            for anchor in R["anchors"](query):
                candidates = [d for d in valid if (group is None or d.meta["group"] == group)
                              and R["literal"](d.content, anchor)]
                if candidates:
                    scoped = retriever.run(query=query, filters={"field":"id","operator":"in","value":[d.id for d in candidates]}, top_k=10)["documents"]
                    scoped = [d for d in scoped if R["literal"](d.content, anchor)]
                    for d in scoped[:2]:
                        pool[d.id] = d
                    anchor_report[anchor] = {"literal_candidates":len(candidates),"protected":[d.meta["window"] for d in scoped[:2]]}
                else:
                    anchor_report[anchor] = {"literal_candidates":0,"protected":[]}
            for d in hits:
                pool.setdefault(d.id,d)
            hits = list(pool.values())
            print("ANCHORS:", json.dumps(anchor_report,ensure_ascii=False),flush=True)
        elapsed = round((monotonic()-started)*1000,3)
        target = targets.get(cid)
        exact_ranks = ([i for i,d in enumerate(hits,1) if norm(target["premise"]) in norm(d.content)]
                       if target else None)
        rows.append({"profile":name,"case":cid,"query":query,"ms":elapsed,
                     "exact_ranks":exact_ranks,"anchors":anchor_report,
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
    if args.research_plan:
        print(name, "GOALS:", len(rr), "SEMANTIC COVERAGE: PENDING REVIEW")
        continue
    print(name, "TOP1:",sum(1 in r["exact_ranks"] for r in rr),
          "TOP3:",sum(any(k<=3 for k in r["exact_ranks"]) for r in rr),
          "TOP10:",sum(bool(r["exact_ranks"]) for r in rr),"/",len(rr))
print("RESULTS:",out,flush=True)
