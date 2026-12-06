#!/usr/bin/env python3
"""Compare native TEI reranking on saved V1 candidates; no generation or index writes."""
import argparse,json,os,re,runpy,time,urllib.request
from pathlib import Path
from haystack import Document
from haystack_integrations.components.rankers.huggingface_api import HuggingFaceTEIRanker
p=argparse.ArgumentParser()
p.add_argument("evidence",type=Path)
p.add_argument("--url",default="http://192.168.0.171:6382")
a=p.parse_args()
saved=json.loads(a.evidence.read_text())
query=saved["queries"][-1]
assert "ORA-01552" in query and "SQL" in query
with urllib.request.urlopen(a.url+"/info",timeout=10) as r: info=json.load(r)
assert "reranker" in info["model_type"]
print("MODEL",info["model_id"],"QUERY",query,flush=True)
pool={}
for group in saved["per_query"]:
    for key in ("bm25","vector"):
        for row in group[key]:
            d=Document.from_dict(row)
            assert d.meta.get("product")=="oracle-db" and d.meta.get("version")=="19c"
            pool.setdefault(d.id,d)
docs=list(pool.values())
print("CANDIDATES",len(docs),flush=True)
ranker=HuggingFaceTEIRanker(url=a.url,raw_scores=True,timeout=300,max_retries=0,token=None)
ranked=[]
batch=min(8,info["max_client_batch_size"])
t=time.perf_counter()
for i in range(0,len(docs),batch):
    group=docs[i:i+batch]
    result=ranker.run(query=query,documents=group,top_k=len(group))["documents"]
    assert {d.id for d in result}=={d.id for d in group}
    assert all(d.score is not None for d in result)
    ranked.extend(result)
    print("RANKED",len(ranked),"/",len(docs),"SECONDS",round(time.perf_counter()-t,3),flush=True)
ranked.sort(key=lambda d:d.score,reverse=True)
elapsed=round(time.perf_counter()-t,3)
core=runpy.run_path(str(Path(__file__).resolve().parents[1]/"skynet-tecnico"/"pipeline_wrapper.py"))
filt={"operator":"AND","conditions":[{"field":"meta.product","operator":"==","value":"oracle-db"},{"field":"meta.version","operator":"==","value":"19c"}]}
protected=[d for d in core["bm"].run(query="ORA-01552",filters=filt)["documents"] if re.search(r"(?<![\w$])ORA-01552(?![\w$])",d.content or "",re.I)][:2]
assert protected
markers=["ORA-01552","V$PARAMETER","V$ROLLSTAT","V$ROLLNAME","DBA_ROLLBACK_SEGS","UNDO_MANAGEMENT","UNDO_TABLESPACE","ROLLBACK_SEGMENTS"]
def hits(s): return [m for m in markers if re.search(r"(?<![\w$])"+re.escape(m)+r"(?![\w$])",s,re.I)]
cache={}
results=[]
for k in (4,8,12):
    selected=list({d.id:d for d in protected}.values())
    seen={d.id for d in selected}
    for d in ranked:
        if len(selected)>=k: break
        if d.id not in seen:
            selected.append(d)
            seen.add(d.id)
    rows=[]
    for d in selected:
        if d.id not in cache:
            cache[d.id]="\n".join(core["win"].run(retrieved_documents=[d],window_size=1)["context_windows"])
        txt=cache[d.id]
        rows.append(dict(id=d.id,file=d.meta.get("file_name"),page=d.meta.get("page_number"),markers=hits(txt),text=txt))
    coverage=sorted({m for r in rows for m in r["markers"]})
    print("TOP",k,"DOCS",len(rows),"WORDS",sum(len(r["text"].split()) for r in rows),"COVERAGE",len(coverage),"/8","MISSING",sorted(set(markers)-set(coverage)),flush=True)
    for r in rows: print(r["file"],"PAGE",r["page"],"MARKERS",r["markers"],flush=True)
    results.append(dict(k=k,coverage=coverage,contexts=rows))
print("RERANK_SECONDS",elapsed,flush=True)
os.umask(0o077)
dest=a.evidence.with_name(a.evidence.stem+"-rerank-"+Path(info["model_id"]).name+"-"+time.strftime("%Y%m%d-%H%M%S")+".json")
dest.write_text(json.dumps(dict(model=info,query=query,rerank_seconds=elapsed,ranked=[d.to_dict() for d in ranked],protected=[d.id for d in protected],results=results),ensure_ascii=False,indent=2,default=str))
print("LOCAL EVIDENCE:",dest)
