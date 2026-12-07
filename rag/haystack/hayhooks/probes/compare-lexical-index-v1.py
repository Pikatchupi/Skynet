#!/usr/bin/env python3
"""Read-only paired comparison; same embeddings and native fusion, full evidence saved."""
import copy,json,time,datetime
from pathlib import Path
from opensearchpy import OpenSearch
from haystack.components.joiners import DocumentJoiner
from haystack.components.retrievers import SentenceWindowRetriever
from haystack_integrations.document_stores.opensearch import OpenSearchDocumentStore
from haystack_integrations.components.retrievers.opensearch import OpenSearchBM25Retriever,OpenSearchEmbeddingRetriever
from haystack_integrations.components.embedders.huggingface_api import HuggingFaceAPITextEmbedder
SRC="skynet-hs-multi-cosine-v1"
DST="skynet-hs-multi-lexical-v1"
ROOT=Path("/opt/haystack/benchmark/results")
def emit(label,x): print(label,json.dumps(x,ensure_ascii=False,default=str),flush=True)
def scope(p,v): return {"operator":"AND","conditions":[{"field":"meta.product","operator":"==","value":p},{"field":"meta.version","operator":"==","value":v}]}
def custom(profile,filt):
    clauses=[{"match":{"content":{"query":"$query","analyzer":"skynet_standard_es"}}}]
    if profile in ("TECH","TITLE"):
        clauses.append({"match":{"content.technical":{"query":"$query","analyzer":"skynet_technical_es","boost":2}}})
    if profile=="TITLE":
        clauses.append({"multi_match":{"query":"$query","fields":["title.text^2","document_type.text"],"analyzer":"skynet_technical_es","type":"best_fields"}})
    q={"should":clauses,"minimum_should_match":1}
    if filt is not None:q["filter"]="$filters"
    return {"query":{"bool":q}}
def main():
    c=OpenSearch("http://127.0.0.1:9200")
    stores={i:OpenSearchDocumentStore(hosts="http://127.0.0.1:9200",index=i,embedding_dim=1024,use_ssl=False,verify_certs=False,create_index=False) for i in (SRC,DST)}
    counts={i:s.count_documents() for i,s in stores.items()}
    assert counts=={SRC:51810,DST:51810}
    bm={i:OpenSearchBM25Retriever(document_store=s,top_k=10) for i,s in stores.items()}
    vec=OpenSearchEmbeddingRetriever(document_store=stores[SRC],top_k=10,efficient_filtering=True)
    windows=SentenceWindowRetriever(document_store=stores[SRC],window_size=1)
    emb=HuggingFaceAPITextEmbedder(api_type="text_embeddings_inference",api_params={"url":"http://192.168.0.171:6381"},token=None,truncate=False)
    join=DocumentJoiner(join_mode="reciprocal_rank_fusion",top_k=6)
    cases=[
        ("ZFS","¿Qué es ZFS y cómo funciona?",None,"ZFS"),
        ("ORA","Oracle 19c ORA-01552: causa y acción oficial",scope("oracle-db","19c"),"ORA-01552"),
        ("VIEW","Oracle 19c V$ROLLSTAT: descripción y columnas",scope("oracle-db","19c"),"V$ROLLSTAT"),
        ("PG","PostgreSQL 18.7 diferencias entre VACUUM y VACUUM FULL",scope("postgresql","18.7"),"VACUUM"),
        ("UNDO","Oracle 19c diferencia entre UNDO_RETENTION y RETENTION GUARANTEE",scope("oracle-db","19c"),"UNDO_RETENTION"),
        ("SMF","Solaris 11.3 how to list service dependencies with svcs",scope("solaris","11.3"),"svcs"),
        ("NEG","Oracle 19c ORA-99999 causa y acción oficial",scope("oracle-db","19c"),"ORA-99999"),
        ("COMPARE","Diferencias entre ZFS de Solaris y LVM de Linux",None,"LVM"),
    ]
    report={"counts":counts,"cases":[],"design":"Same vector candidates from original index for all profiles. No automatic routing or LLM. Boosts exploratory, not optimized."}
    for name,q,filt,anchor in cases:
        t=time.perf_counter()
        v=vec.run(query_embedding=emb.run(text=q)["embedding"],filters=filt)["documents"]
        case={"id":name,"query":q,"filters":filt,"anchor":anchor,"profiles":{},"vector":[d.to_dict() for d in v]}
        for profile in ("BASE","STOP","TECH","TITLE"):
            start=time.perf_counter()
            args={"query":q,"filters":filt}
            if profile!="BASE":args["custom_query"]=custom(profile,filt)
            b=bm[SRC if profile=="BASE" else DST].run(**args)["documents"]
            fused=join.run(documents=[copy.deepcopy(b),copy.deepcopy(v)])["documents"]
            if filt:
                for d in b+fused:
                    assert all(d.meta.get(x["field"].split(".")[-1])==x["value"] for x in filt["conditions"]), "Scope regression"
            selected=[]
            for d in fused:
                ws=windows.run(retrieved_documents=[d])["context_windows"]
                assert len(ws)==1
                selected.append({"id":d.id,"meta":d.meta,"score":d.score,"content":d.content,"window":ws[0]})
            case["profiles"][profile]={"bm25":[d.to_dict() for d in b],"selected":selected,"ms":round((time.perf_counter()-start)*1000,2)}
            def short(d):
                text=d.content or ""; pos=text.casefold().find(anchor.casefold()); start=max(0,pos-60)
                return {"file":d.meta.get("file_name"),"page":d.meta.get("page_number"),"anchor":pos>=0,"sample":text[start:start+220].replace("\n"," ")}
            emit("PROFILE",{"case":name,"profile":profile,"ms":case["profiles"][profile]["ms"],"bm25":[short(d) for d in b[:3]],"selected":[short(d) for d in fused],"anchor_windows":sum(anchor.casefold() in d["window"].casefold() for d in selected)})
        case["ms"]=round((time.perf_counter()-t)*1000,2)
        report["cases"].append(case)
    # Verify the exact previously explained false match using equivalent query clauses.
    bad="4d04f9633ecb55cc52e6e334aeecdc4d151610b817e9f0e3c06774d127a14f90"
    for profile in ("BASE","STOP","TECH","TITLE"):
        q="¿Qué es ZFS y cómo funciona?"
        body={"query":{"match":{"content":q}}} if profile=="BASE" else json.loads(json.dumps(custom(profile,None)).replace("$query",q))
        result=c.explain(index=SRC if profile=="BASE" else DST,id=bad,body=body)
        emit("FALSE_MATCH",{"profile":profile,"matched":result["matched"]})
        report.setdefault("false_match",{})[profile]=result["matched"]
    assert {i:s.count_documents() for i,s in stores.items()}==counts
    ROOT.mkdir(parents=True,exist_ok=True)
    output=ROOT/("compare-lexical-index-v1-"+datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d-%H%M%S-%f")+".json")
    output.write_text(json.dumps(report,ensure_ascii=False,indent=2,default=str)+"\n")
    output.chmod(0o600)
    emit("FINAL",{"evidence":str(output),"counts":counts,"llm_called":False,"deployed":False})
    print("COMPARISON COMPLETE — inspect evidence, not just anchor counts.")
if __name__=="__main__":main()
