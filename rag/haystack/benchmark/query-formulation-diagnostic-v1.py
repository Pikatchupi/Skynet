#!/usr/bin/env python3
"""Read-only comparison of four retrieval formulations against saved S01 question."""
import json,re,time
from pathlib import Path
from haystack_integrations.document_stores.opensearch import OpenSearchDocumentStore
from haystack_integrations.components.retrievers.opensearch import OpenSearchBM25Retriever,OpenSearchEmbeddingRetriever
from haystack_integrations.components.embedders.huggingface_api import HuggingFaceAPITextEmbedder
from haystack.components.retrievers import SentenceWindowRetriever
ROOT=Path("/opt/haystack/benchmark")
def main():
    original=json.loads((ROOT/"results/gemma-rag-smoke-v1-20261206-162756-837358/S01-input.json").read_text())["question"]
    queries={"A":"ORA-01552","B":"ORA-01552 SYSAUDIT","C":"ORA-01552 system rollback segment non-system tablespace","D":original}
    store=OpenSearchDocumentStore(hosts="http://127.0.0.1:9200",index="skynet-hs-multi-cosine-v1",embedding_dim=1024,use_ssl=False,verify_certs=False)
    assert store.count_documents()==51810
    bm=OpenSearchBM25Retriever(document_store=store,top_k=10)
    vec=OpenSearchEmbeddingRetriever(document_store=store,top_k=10,efficient_filtering=True)
    emb=HuggingFaceAPITextEmbedder(api_type="text_embeddings_inference",api_params={"url":"http://192.168.0.171:6381"},token=None,truncate=False)
    win=SentenceWindowRetriever(document_store=store,window_size=1)
    filt={"operator":"AND","conditions":[{"field":"meta.product","operator":"==","value":"oracle-db"},{"field":"meta.version","operator":"==","value":"19c"}]}
    anchor=re.compile(r"\bORA-01552\b",re.I)
    rows=[]
    for label,q in queries.items():
        print("\n=====",label,q,"=====",flush=True)
        t=time.perf_counter()
        a=bm.run(query=q,filters=filt)["documents"]
        b=vec.run(query_embedding=emb.run(text=q)["embedding"],filters=filt)["documents"]
        print("Retrieval ms",round((time.perf_counter()-t)*1000,2))
        cache={}
        for method,docs in (("BM25",a),("VECTOR",b)):
            for rank,d in enumerate(docs,1):
                if d.id not in cache:
                    cache[d.id]="\n".join(win.run(retrieved_documents=[d],window_size=1)["context_windows"])
                txt=cache[d.id]
                matches=list(anchor.finditer(txt))
                row={"query":label,"method":method,"rank":rank,"id":d.id,"meta":d.meta,"score":d.score,"anchor_matches":len(list(anchor.finditer(d.content or ""))),"window_matches":len(matches),"text":txt}
                rows.append(row)
                print(method,rank,d.meta.get("file_name"),"page",d.meta.get("page_number"),"anchor",row["anchor_matches"],"window",len(matches))
                if matches and rank<=3:
                    m=matches[0];print(txt[max(0,m.start()-80):m.start()+1200])
    path=ROOT/"query-formulation-diagnostic-v1.json"
    path.write_text(json.dumps({"queries":queries,"rows":rows},ensure_ascii=False,indent=2))
    print("\nSUMMARY (first rank containing literal error in expanded window)")
    for label in queries:
        for method in ("BM25","VECTOR"):
            found=[r["rank"] for r in rows if r["query"]==label and r["method"]==method and r["window_matches"]]
            print(label,method,min(found) if found else "NOT FOUND TOP10")
    print("DIAGNOSTIC COMPLETED",path)
if __name__=="__main__":main()
