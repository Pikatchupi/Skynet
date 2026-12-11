#!/usr/bin/env python3
"""Read-only passage-level ranking of existing MCP windows. No production filtering."""
import json
import os
import runpy
import time
from pathlib import Path
from haystack import Document
from haystack.components.joiners import DocumentJoiner
from haystack.components.preprocessors import DocumentSplitter
from haystack.components.retrievers import SentenceWindowRetriever
from haystack_integrations.document_stores.opensearch import OpenSearchDocumentStore
from haystack_integrations.components.retrievers.opensearch import OpenSearchBM25Retriever, OpenSearchEmbeddingRetriever
from haystack_integrations.components.embedders.huggingface_api import HuggingFaceAPITextEmbedder
from haystack_integrations.components.rankers.huggingface_api import HuggingFaceTEIRanker

m = runpy.run_path("/opt/haystack/pipelines-mcp/search_knowledge/pipeline_wrapper.py")
store = OpenSearchDocumentStore(hosts="http://127.0.0.1:9200", index=m["INDEX"],
    embedding_dim=1024, create_index=False, use_ssl=False, verify_certs=False)
bm = OpenSearchBM25Retriever(document_store=store)
vec = OpenSearchEmbeddingRetriever(document_store=store, efficient_filtering=True)
emb = HuggingFaceAPITextEmbedder(api_type="text_embeddings_inference",
    api_params={"url":m["TEI"]}, token=None, truncate=False)
join = DocumentJoiner(join_mode="reciprocal_rank_fusion",top_k=6)
win = SentenceWindowRetriever(document_store=store,window_size=1)
catalog = m["discover_catalog"](store)
splitter = DocumentSplitter(split_by="word",split_length=120,split_overlap=30)
ranker = HuggingFaceTEIRanker(url="http://192.168.0.171:6382",token=None,timeout=60,max_retries=0)
cases = [
    ("R01","ORA-01552 Oracle 19c cause"),
    ("R02","Oracle 19c V$ROLLSTAT columnas y significado"),
    ("R03","Oracle 19c ORA-01552 diagnóstico rollback SYSTEM SYSAUDIT consultas SQL de solo lectura"),
    ("R04","PostgreSQL 18 ¿qué es MVCC?"),
]
os.umask(0o077)
dest = Path("/opt/haystack/benchmark/results") / ("passage-probe-" + time.strftime("%Y%m%d-%H%M%S"))
dest.mkdir(parents=True,exist_ok=False)
for case,q in cases:
    print("\n====",case,q,"====",flush=True)
    t = time.monotonic()
    plan = m["interpret"]([{"role":"user","content":q}],catalog)
    contexts,missing,protected = m["retrieve"](plan,bm,vec,emb,join,win)
    baseline,used = m["evidence_text"](contexts)
    print(f"BASELINE windows={len(used)} chars={len(baseline)} retrieval_s={time.monotonic()-t:.3f}",flush=True)
    parents = {c["label"]:c for c in used}
    docs = [Document(id=c["label"],content=c["text"],meta={"window_label":c["label"]}) for c in used]
    passages = splitter.run(documents=docs)["documents"]
    # Preserve exact text and provenance; do not silently accept altered snippets.
    for d in passages:
        assert d.content in parents[d.meta["window_label"]]["text"], "Splitter output not a literal substring"
    print("PASSAGES",len(passages),flush=True)
    ranked=[]
    t=time.monotonic()
    try:
        for i in range(0,len(passages),16):
            batch=passages[i:i+16]
            out=ranker.run(query=q,documents=batch,top_k=len(batch))["documents"]
            assert {d.id for d in out} == {d.id for d in batch}, "Incomplete ranking"
            assert all(d.score is not None for d in out)
            ranked.extend(out)
            print(f"  scored {len(ranked)}/{len(passages)}",flush=True)
    except Exception as e:
        print("RANKING FAILED; no filtering:",repr(e),flush=True)
        continue
    elapsed=time.monotonic()-t
    ranked.sort(key=lambda d:d.score,reverse=True)
    rows=[]
    for d in ranked:
        c=parents[d.meta["window_label"]]
        rows.append({"score":d.score,"window":c["label"],"protected_parent":c["protected"],
            "file":c["meta"].get("file_name"),"window_pages":c["window_pages"],
            "text":d.content,"anchors":[a for a in plan["anchors"] if m["literal"](d.content,a)]})
    (dest/(case+".json")).write_text(json.dumps({"query":q,"baseline":baseline,"missing":missing,
        "protected":protected,"ranking_seconds":elapsed,"passages":rows},ensure_ascii=False,indent=2))
    print(f"RANK seconds={elapsed:.3f} scored={len(rows)}",flush=True)
    for k in (1,3,5):
        print(f"TOP{k} text_chars={sum(len(x['text']) for x in rows[:k])}",flush=True)
    for i,x in enumerate(rows[:3],1):
        print(f"\nPASSAGE {i} score={x['score']:.6f} window={x['window']} pages={x['window_pages']} anchors={x['anchors']} file={x['file']}",flush=True)
        print(x["text"],flush=True)
print("\nEVIDENCE:",dest,flush=True)
print("PROBE COMPLETE — NO INDEX OR SERVICE CHANGES",flush=True)
