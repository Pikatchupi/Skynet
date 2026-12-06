#!/usr/bin/env python3
"""Read-only CPU/GPU parity diagnosis."""
import json,urllib.request
from pathlib import Path
import numpy as np
from opensearchpy import OpenSearch,helpers
from haystack_integrations.document_stores.opensearch import OpenSearchDocumentStore
from haystack_integrations.components.retrievers.opensearch import OpenSearchBM25Retriever,OpenSearchEmbeddingRetriever
from haystack_integrations.components.embedders.huggingface_api import HuggingFaceAPITextEmbedder
ROOT=Path("/opt/haystack/benchmark")
INDEX="skynet-hs-multi-v1"
URLS={"gpu":"http://192.168.0.171:6380","cpu":"http://192.168.0.169:6380"}
def main():
    cases=[q for group in ("logs","semantic","identifiers") for q in json.loads((Path(__file__).parent/"datasets"/f"validation-v1-{group}.json").read_text())]
    cases=[q for q in cases if q["id"] in {"V001","V008","V033","V034","V037","V042","V049","V060","V064","V069","V081","V087"}]
    client=OpenSearch(hosts=["http://127.0.0.1:9200"])
    assert client.count(index=INDEX)["count"]==51810
    store=OpenSearchDocumentStore(hosts="http://127.0.0.1:9200",index=INDEX,embedding_dim=1024,use_ssl=False,verify_certs=False)
    bm=OpenSearchBM25Retriever(document_store=store,top_k=10)
    vec=OpenSearchEmbeddingRetriever(document_store=store,top_k=10,efficient_filtering=True)
    emb={k:HuggingFaceAPITextEmbedder(api_type="text_embeddings_inference",api_params={"url":u},token=None,truncate=False) for k,u in URLS.items()}
    info={}
    for k,u in URLS.items():
        with urllib.request.urlopen(u+"/info",timeout=10) as f:info[k]=json.load(f)
        print(k,json.dumps(info[k]),flush=True)
    cache={};rows=[]
    for q in cases:
        key=(q["product"],q["version"])
        filt={"operator":"AND","conditions":[{"field":"meta.product","operator":"==","value":key[0]},{"field":"meta.version","operator":"==","value":key[1]}]}
        if key not in cache:
            docs=list(helpers.scan(client,index=INDEX,query={"query":{"bool":{"filter":[{"term":{"product":key[0]}},{"term":{"version":key[1]}}]}},"_source":["embedding"]},size=300))
            assert docs,key
            keys=[d["_id"] for d in docs]
            mat=np.asarray([d["_source"]["embedding"] for d in docs],dtype=np.float32)
            mat/=np.linalg.norm(mat,axis=1,keepdims=True)
            cache[key]=(keys,mat)
        keys,mat=cache[key]
        for lang in ("original","english"):
            query=q[lang]
            b1=[d.id for d in bm.run(query=query,filters=filt)["documents"]]
            v={k:np.asarray(e.run(text=query)["embedding"],dtype=np.float32) for k,e in emb.items()}
            assert all(x.shape==(1024,) and np.isfinite(x).all() and np.linalg.norm(x)>0 for x in v.values())
            n={k:float(np.linalg.norm(x)) for k,x in v.items()}
            unit={k:x/n[k] for k,x in v.items()}
            cos=float(unit["gpu"]@unit["cpu"])
            exact={k:[keys[i] for i in np.argsort(-(mat@x))[:10]] for k,x in unit.items()}
            ann={k:[d.id for d in vec.run(query_embedding=x.tolist(),filters=filt)["documents"]] for k,x in v.items()}
            again=[d.id for d in vec.run(query_embedding=v["gpu"].tolist(),filters=filt)["documents"]]
            b2=[d.id for d in bm.run(query=query,filters=filt)["documents"]]
            overlap=lambda a,b:len(set(a)&set(b))
            row=dict(id=q["id"],language=lang,product=key[0],version=key[1],query=query,cosine=cos,norms=n,exact_overlap=overlap(exact["gpu"],exact["cpu"]),ann_overlap=overlap(ann["gpu"],ann["cpu"]),gpu_ann_recall=overlap(exact["gpu"],ann["gpu"]),cpu_ann_recall=overlap(exact["cpu"],ann["cpu"]),gpu_repeat_overlap=overlap(ann["gpu"],again),bm25_repeat_equal=b1==b2,exact=exact,ann=ann,bm25=b1)
            rows.append(row)
            print(q["id"],lang,"cos",round(cos,8),"norms",n,"exact",row["exact_overlap"],"ANN",row["ann_overlap"],"ANN/EXACT",row["gpu_ann_recall"],row["cpu_ann_recall"],"repeat",row["gpu_repeat_overlap"],"BM25",row["bm25_repeat_equal"],flush=True)
    target=ROOT/"cpu-gpu-parity-diagnostic-v1.json"
    target.write_text(json.dumps({"info":info,"rows":rows},indent=2)+"\n")
    print("DIAGNOSTIC COMPLETED",len(rows),"queries",target)
if __name__=="__main__":main()
