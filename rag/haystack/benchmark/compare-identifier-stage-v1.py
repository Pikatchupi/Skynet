#!/usr/bin/env python3
"""Compare original and normalized indexes with identical six-file search scope.
Read-only. Test exact identifiers and regression queries using native retrievers.
"""
import json,re,time,hashlib
from pathlib import Path
from collections import Counter
from haystack_integrations.document_stores.opensearch import OpenSearchDocumentStore
from haystack_integrations.components.retrievers.opensearch import OpenSearchBM25Retriever,OpenSearchEmbeddingRetriever
from haystack_integrations.components.embedders.huggingface_api import HuggingFaceAPITextEmbedder
from haystack.components.retrievers import SentenceWindowRetriever
from opensearchpy import OpenSearch,helpers
ROOT=Path("/opt/haystack/benchmark")
MAIN="skynet-hs-multi-v1"
STAGE="skynet-hs-identifier-repair-v1"
def exact(s):return re.compile(r"(?<![\w$])"+re.escape(s)+r"(?![\w$])",re.I)
def main():
    plan=json.loads((ROOT/"identifier-repair-plan-v1.json").read_text())
    stage=json.loads((ROOT/"identifier-stage-v1.json").read_text())
    assert stage["main"]==MAIN and stage["stage"]==STAGE
    assert stage["plan_sha256"]==hashlib.sha256((ROOT/"identifier-repair-plan-v1.json").read_bytes()).hexdigest()
    client=OpenSearch(hosts=["http://127.0.0.1:9200"])
    assert client.count(index=MAIN)["count"]==51810
    assert client.count(index=STAGE)["count"]==7748
    systems={}
    for index in (MAIN,STAGE):
        store=OpenSearchDocumentStore(hosts="http://127.0.0.1:9200",index=index,embedding_dim=1024,use_ssl=False,verify_certs=False)
        systems[index]=(OpenSearchBM25Retriever(document_store=store,top_k=10),OpenSearchEmbeddingRetriever(document_store=store,top_k=10,efficient_filtering=True),SentenceWindowRetriever(document_store=store,window_size=1))
    emb=HuggingFaceAPITextEmbedder(api_type="text_embeddings_inference",api_params={"url":"http://192.168.0.171:6380"},token=None)
    cases=[]
    for r in plan["documents"]:
        for term in sorted({e["replacement"] for e in r["edits"]}):
            cases.append({"kind":"identifier","file":r["file"],"query":term,"terms":[term]})
        if "_reference_" in r["file"] and "_backup-" not in r["file"]:
            for q,terms in [("V$ROLLSTAT column descriptions",["V$ROLLSTAT","RSSIZE","WRITES","XACTS"]),("V$PGA_TARGET_ADVICE",["V$PGA_TARGET_ADVICE","PGA_TARGET_FOR_ESTIMATE"]),("V$SESSION",["V$SESSION","SID","SERIAL#","STATUS"]),("V$INSTANCE",["V$INSTANCE","INSTANCE_NAME","STATUS"])]:
                cases.append({"kind":"regression","file":r["file"],"query":q,"terms":terms})
    results=[]
    started=time.perf_counter()
    for i,c in enumerate(cases,1):
        filt={"field":"meta.file_name","operator":"==","value":c["file"]}
        e=emb.run(text=c["query"])["embedding"]
        row={**c}
        for index,(bm,vec,win) in systems.items():
            b=bm.run(query=c["query"],filters=filt)["documents"]
            v=vec.run(query_embedding=e,filters=filt)["documents"]
            def hits(ds):return [d for d in ds if all(exact(t).search(d.content or "") for t in c["terms"])]
            union=list({d.id:d for d in b[:3]+v[:3]}.values())
            windows=[]
            for d in union:
                windows.extend(win.run(retrieved_documents=[d],window_size=1)["context_windows"])
            row[index]={"bm25_top1":bool(hits(b[:1])),"bm25_top10":bool(hits(b)),"vector_top10":bool(hits(v)),"union_window":any(all(exact(t).search(w) for t in c["terms"]) for w in windows),"bm25_first_exact_rank":next((j for j,d in enumerate(b,1) if hits([d])),None)}
        results.append(row)
        if i%50==0:print("PROGRESS",i,"/",len(cases),flush=True)
    for kind in ("identifier","regression"):
        subset=[r for r in results if r["kind"]==kind]
        print("=====",kind,len(subset),"=====")
        for metric in ("bm25_top1","bm25_top10","vector_top10","union_window"):
            old=sum(r[MAIN][metric] for r in subset);new=sum(r[STAGE][metric] for r in subset)
            gains=sum(not r[MAIN][metric] and r[STAGE][metric] for r in subset)
            losses=sum(r[MAIN][metric] and not r[STAGE][metric] for r in subset)
            print(metric,"before",old,"after",new,"gains",gains,"losses",losses)
        for r in subset:
            if kind=="regression" or (r[MAIN]["union_window"] and not r[STAGE]["union_window"]):
                print(r["file"],r["query"],"before",r[MAIN],"after",r[STAGE])
    target=ROOT/"identifier-stage-comparison-v1.json"
    target.write_text(json.dumps({"main":MAIN,"stage":STAGE,"cases":results},indent=2)+"\n")
    print("COMPARISON COMPLETED",len(cases),"cases",round(time.perf_counter()-started,2),"s",target)
    print("MAIN INDEX UNCHANGED")
if __name__=="__main__":main()
