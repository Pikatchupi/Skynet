#!/usr/bin/env python3
"""Read-only comparison of current MCP candidates and isolated TEI reranker."""
import copy
import json
import runpy
import time
import urllib.request
import urllib.error
from haystack.components.joiners import DocumentJoiner
from haystack_integrations.document_stores.opensearch import OpenSearchDocumentStore
from haystack_integrations.components.retrievers.opensearch import OpenSearchBM25Retriever, OpenSearchEmbeddingRetriever
from haystack_integrations.components.embedders.huggingface_api import HuggingFaceAPITextEmbedder

m = runpy.run_path("/opt/haystack/pipelines-mcp/search_knowledge/pipeline_wrapper.py")
store = OpenSearchDocumentStore(hosts="http://127.0.0.1:9200", index=m["INDEX"],
    embedding_dim=1024, create_index=False, use_ssl=False, verify_certs=False)
bm = OpenSearchBM25Retriever(document_store=store)
vec = OpenSearchEmbeddingRetriever(document_store=store, efficient_filtering=True)
emb = HuggingFaceAPITextEmbedder(api_type="text_embeddings_inference",
    api_params={"url":m["TEI"]}, token=None, truncate=False)
join = DocumentJoiner(join_mode="reciprocal_rank_fusion",top_k=6)
catalog = m["discover_catalog"](store)

def rerank(q, docs):
    req = urllib.request.Request("http://192.168.0.171:6382/rerank",
        data=json.dumps({"query":q,"texts":[d.content for d in docs]}).encode(),
        headers={"Content-Type":"application/json"})
    start=time.monotonic()
    try:
        with urllib.request.urlopen(req,timeout=60) as r:
            result=json.load(r)
        assert sorted(x["index"] for x in result)==list(range(len(docs)))
        return result,time.monotonic()-start
    except urllib.error.HTTPError as e:
        print("HTTP",e.code,e.read().decode()[:1000],flush=True)
        return None,time.monotonic()-start

cases = [
    ("R01","ORA-01552 Oracle 19c cause"),
    ("R02","Oracle 19c V$ROLLSTAT columnas y significado"),
    ("R03","Oracle 19c ORA-01552 diagnóstico rollback SYSTEM SYSAUDIT consultas SQL de solo lectura"),
    ("R04","PostgreSQL 18 ¿qué es MVCC?"),
]
for case,q in cases:
    print("\n====",case,q,"====",flush=True)
    plan=m["interpret"]([{"role":"user","content":q}],catalog)
    f=plan["filters"]
    exact={}
    for a in plan["anchors"]:
        hits=bm.run(query=q,filters=f,top_k=10,custom_query=m["custom_query"](f,a))["documents"]
        for d in [d for d in hits if m["literal"](d.content,a)][:2]:
            exact[d.id]=d
    lex=bm.run(query=q,filters=f,top_k=10,custom_query=m["custom_query"](f))["documents"]
    sem=vec.run(query_embedding=emb.run(text=q)["embedding"],filters=f,top_k=10)["documents"]
    fused=join.run(documents=[copy.deepcopy(lex),copy.deepcopy(sem)])["documents"]
    pool=dict(exact)
    for d in fused:
        pool.setdefault(d.id,d)
    docs=list(pool.values())
    if not docs:
        print("NO CANDIDATES")
        continue
    for i,d in enumerate(docs):
        print(f"D{i+1} protected={d.id in exact} chars={len(d.content)} page={d.meta.get('page_number')} file={d.meta.get('file_name')}",flush=True)
    result,elapsed=rerank(q,docs)
    print(f"BATCH seconds={elapsed:.3f}",flush=True)
    if result is None:
        print("BATCH FAILED: checking individually; unscored candidates must not be discarded")
        result=[]
        for i,d in enumerate(docs):
            single,t=rerank(q,[d])
            if single is None:
                print(f"D{i+1} UNSCORED seconds={t:.3f}",flush=True)
            else:
                result.append({"index":i,"score":single[0]["score"]})
                print(f"D{i+1} seconds={t:.3f}",flush=True)
    for x in sorted(result,key=lambda x:-x["score"]):
        i=x["index"]
        d=docs[i]
        preview=" ".join(d.content.split())[:220]
        print(f"D{i+1} score={x['score']:.8f} protected={d.id in exact} | {preview}",flush=True)
print("\nPROBE COMPLETE — NO INDEX OR SERVICE CHANGES",flush=True)
