#!/usr/bin/env python3
"""Replay saved queries with native Haystack retrievers and per-query quotas.
No generation, no index writes, no changes to the running service.
"""
import json
import re
import runpy
import sys
import time
import os
from pathlib import Path
from haystack.components.joiners import DocumentJoiner

src = Path(sys.argv[1])
saved = json.loads(src.read_text())
queries = saved["queries"]
assert len(queries) == 5 and all(isinstance(q, str) and q.strip() for q in queries)
core = runpy.run_path(str(Path(__file__).resolve().parents[1] / "skynet-tecnico" / "pipeline_wrapper.py"))
filt = {"operator":"AND","conditions":[{"field":"meta.product","operator":"==","value":"oracle-db"},{"field":"meta.version","operator":"==","value":"19c"}]}
markers = ["ORA-01552","V$PARAMETER","V$ROLLSTAT","V$ROLLNAME","DBA_ROLLBACK_SEGS","UNDO_MANAGEMENT","UNDO_TABLESPACE","ROLLBACK_SEGMENTS"]
def hits(text):
    return [m for m in markers if re.search(r"(?<![\w$])"+re.escape(m)+r"(?![\w$])",text,re.I)]
start = time.perf_counter()
protected = [d for d in core["bm"].run(query="ORA-01552",filters=filt)["documents"] if "ORA-01552" in (d.content or "")][:2]
assert protected
per_query=[]
for i,q in enumerate(queries):
    b=core["bm"].run(query=q,filters=filt,top_k=10)["documents"]
    v=core["vec"].run(query_embedding=core["emb"].run(text=q)["embedding"],filters=filt,top_k=10)["documents"]
    ranked=DocumentJoiner(join_mode="reciprocal_rank_fusion").run(documents=[b,v])["documents"]
    per_query.append((b,v,ranked))
    print("QUERY",i+1,q)
    print(" RAW BM25", sorted({m for d in b for m in hits(d.content or "")}))
    print(" RAW VECTOR", sorted({m for d in v for m in hits(d.content or "")}))
print("RETRIEVAL_MS",round((time.perf_counter()-start)*1000,2))
cache={}
def window(d):
    assert d.meta.get("product")=="oracle-db" and d.meta.get("version")=="19c"
    if d.id not in cache:
        txt="\n".join(core["win"].run(retrieved_documents=[d],window_size=1)["context_windows"])
        cache[d.id]=dict(id=d.id,file=d.meta.get("file_name"),page=d.meta.get("page_number"),text=txt,markers=hits(txt))
    return cache[d.id]
def evaluate(name, docs):
    seen=set()
    rows=[]
    for d in docs:
        row=window(d)
        key=(row["file"],row["text"])
        if key in seen: continue
        seen.add(key)
        rows.append(row)
    covered=sorted({m for r in rows for m in r["markers"]})
    print("\n",name,"DOCS",len(rows),"WORDS",sum(len(r["text"].split()) for r in rows),"COVERAGE",len(covered),"/8","MISSING",sorted(set(markers)-set(covered)))
    for r in rows:
        print(r["file"],"PAGE",r["page"],"MARKERS",r["markers"])
    return dict(name=name,coverage=covered,contexts=rows)
results=[]
for k in (1,2,3):
    results.append(evaluate("RRF_PER_QUERY_"+str(k),protected+[d for b,v,r in per_query for d in r[:k]]))
for k in (1,2):
    results.append(evaluate("EACH_RETRIEVER_PER_QUERY_"+str(k),protected+[d for b,v,r in per_query for d in b[:k]+v[:k]]))
# A native score-based fusion comparison, now that actual scores are available.
for mode in ("reciprocal_rank_fusion","distribution_based_rank_fusion"):
    ranked=DocumentJoiner(join_mode=mode,top_k=8).run(documents=[ds for b,v,r in per_query for ds in (b,v)])["documents"]
    results.append(evaluate("GLOBAL_"+mode,protected+ranked))
os.umask(0o077)
dest=src.with_name(src.stem+"-diversity-v1.json")
dest.write_text(json.dumps({"queries":queries,"results":results,"per_query":[{"bm25":[d.to_dict() for d in b],"vector":[d.to_dict() for d in v]} for b,v,r in per_query]},ensure_ascii=False,indent=2,default=str))
print("LOCAL EVIDENCE:",dest)
