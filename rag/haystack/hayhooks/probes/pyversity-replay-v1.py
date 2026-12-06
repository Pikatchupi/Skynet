#!/usr/bin/env python3
"""Read-only replay of frozen candidates using native Pyversity MMR/DPP."""
import copy,json,os,re,sys,time
from pathlib import Path
from haystack import Document
from haystack.components.joiners import DocumentJoiner
from haystack_integrations.document_stores.opensearch import OpenSearchDocumentStore
from haystack.components.retrievers import SentenceWindowRetriever
from haystack_integrations.components.rankers.pyversity import PyversityRanker
from pyversity import Strategy

src=Path(sys.argv[1])
gte=Path(sys.argv[2])
saved=json.loads(src.read_text())
g=json.loads(gte.read_text())
groups=[[Document.from_dict(d) for d in x[key]] for x in saved["per_query"] for key in ("bm25","vector")]
ids={d.id for ds in groups for d in ds}
assert ids=={d["id"] for d in g["ranked"]}, "Candidate pools differ"
store=OpenSearchDocumentStore(hosts="http://127.0.0.1:9200",index="skynet-hs-multi-cosine-v1",embedding_dim=1024,return_embedding=True,create_index=False,use_ssl=False,verify_certs=False)
t=time.perf_counter()
docs=store.filter_documents(filters={"field":"id","operator":"in","value":sorted(ids|set(g["protected"]))})
by_id={d.id:d for d in docs}
assert set(by_id)==ids|set(g["protected"]), "Some IDs were not retrieved"
assert all(d.embedding is not None and len(d.embedding)==1024 for d in docs)
assert all(d.meta.get("product")=="oracle-db" and d.meta.get("version")=="19c" for d in docs)
print("EMBEDDINGS",len(docs),"DIM",1024,"MS",round((time.perf_counter()-t)*1000,2),flush=True)
rrf=DocumentJoiner(join_mode="reciprocal_rank_fusion",top_k=len(ids)).run(documents=groups)["documents"]
assert {d.id for d in rrf}==ids
scores={"RRF":{d.id:d.score for d in rrf},"GTE":{d["id"]:d["score"] for d in g["ranked"]}}
protected=list(dict.fromkeys(g["protected"]))
win=SentenceWindowRetriever(document_store=store,window_size=1)
markers=["ORA-01552","V$PARAMETER","V$ROLLSTAT","V$ROLLNAME","DBA_ROLLBACK_SEGS","UNDO_MANAGEMENT","UNDO_TABLESPACE","ROLLBACK_SEGMENTS"]
cache={}
results=[]
for name,score in scores.items():
    # Normalize each score family independently, preserving its ordering.
    lo,hi=min(score.values()),max(score.values())
    assert hi>lo
    base=[]
    for key in sorted(ids-set(protected)):
        d=copy.deepcopy(by_id[key])
        d.score=(score[key]-lo)/(hi-lo)
        base.append(d)
    base.sort(key=lambda d:(-d.score,d.id))
    for strategy in (Strategy.MMR,Strategy.DPP):
        for diversity in (0.0,0.3,0.5,0.7):
            t=time.perf_counter()
            ranked=PyversityRanker(top_k=8-len(protected),strategy=strategy,diversity=diversity).run(documents=copy.deepcopy(base))["documents"]
            elapsed=round((time.perf_counter()-t)*1000,2)
            selected=protected+[d.id for d in ranked]
            rows=[]
            for key in selected:
                d=by_id[key]
                if key not in cache:
                    txt="\n".join(win.run(retrieved_documents=[d],window_size=1)["context_windows"])
                    cache[key]=dict(id=key,file=d.meta.get("file_name"),page=d.meta.get("page_number"),text=txt,markers=[m for m in markers if re.search(r"(?<![\w$])"+re.escape(m)+r"(?![\w$])",txt,re.I)])
                rows.append(cache[key])
            cov=sorted({m for r in rows for m in r["markers"]})
            words=sum(len(r["text"].split()) for r in rows)
            print(name,strategy.name,diversity,"DOCS",len(rows),"WORDS",words,"COVERAGE",len(cov),"/8","MISSING",sorted(set(markers)-set(cov)),"RANK_MS",elapsed,flush=True)
            results.append(dict(score=name,strategy=strategy.name,diversity=diversity,rank_ms=elapsed,coverage=cov,words=words,contexts=rows))
os.umask(0o077)
dest=src.with_name(src.stem+"-pyversity-v1.json")
dest.write_text(json.dumps(dict(results=results),ensure_ascii=False,indent=2))
print("LOCAL EVIDENCE:",dest)
