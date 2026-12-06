#!/usr/bin/env python3
"""Replay saved multi-query candidates using native DocumentJoiner.
No LLM, embedding, or search calls. Saved candidates omit scores, so
rank-based fusion alone is reproducible; score-based modes are not.
"""
import json
import re
import sys
from pathlib import Path
from haystack import Document
from haystack.components.joiners import DocumentJoiner

src=Path(sys.argv[1])
data=json.loads(src.read_text())
markers={"ORA-01552","V$PARAMETER","V$ROLLSTAT","V$ROLLNAME","DBA_ROLLBACK_SEGS","UNDO_MANAGEMENT","UNDO_TABLESPACE","ROLLBACK_SEGMENTS"}
rows={r["id"]:r for group in ("bm25","vector","final") for r in data[group]}
def docs(group):
    return [Document(id=r["id"],content=r["text"],meta={"file_name":r["file"],"page_number":r["page"]}) for r in data[group]]
def coverage(ids):
    # Use saved window when available; otherwise raw candidate text.
    return sorted({m for i in ids for m in rows[i]["markers"]})
results=[]
for weights in ([0.5,0.5],[0.25,0.75],[0,1]):
    for k in (8,12,16,20):
        if weights[0]==0:
            selected=docs("vector")[:k]
        else:
            selected=DocumentJoiner(join_mode="reciprocal_rank_fusion",weights=weights,top_k=k).run(documents=[docs("bm25"),docs("vector")])["documents"]
        ids=list(dict.fromkeys(data["protected"]+[d.id for d in selected]))
        hits=coverage(ids)
        words=sum(len(rows[i]["text"].split()) for i in ids)
        result=dict(weights=weights,k=k,ids=ids,coverage=hits,missing=sorted(markers-set(hits)),saved_words=words)
        results.append(result)
        print("WEIGHTS",weights,"K",k,"DOCS",len(ids),"COVERAGE",len(hits),"/8","MISSING",result["missing"],"SAVED_WORDS",words)
print("NOTE: mixed raw/window coverage is provisional; full window validation required. Scores were not saved, so merge and distribution-based fusion cannot be faithfully replayed.")
dest=src.with_name(src.stem+"-fusion-replay.json")
import os
os.umask(0o077)
dest.write_text(json.dumps(results,ensure_ascii=False,indent=2))
print("LOCAL EVIDENCE:",dest)
