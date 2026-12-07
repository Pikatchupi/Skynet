#!/usr/bin/env python3
"""Paired comparison of plain/enriched vectors with unchanged lexical retrieval.
Same CPU query embedding and same corpus; manual test scope. No LLM or writes to indices.
"""
import copy,datetime,json,statistics,time
from pathlib import Path
from haystack.components.joiners import DocumentJoiner
from haystack.components.retrievers import SentenceWindowRetriever
from haystack_integrations.document_stores.opensearch import OpenSearchDocumentStore
from haystack_integrations.components.retrievers.opensearch import OpenSearchBM25Retriever,OpenSearchEmbeddingRetriever
from haystack_integrations.components.embedders.huggingface_api import HuggingFaceAPITextEmbedder
from importlib.util import spec_from_file_location,module_from_spec
spec=spec_from_file_location("broad",Path(__file__).with_name("broad-retrieval-v1.py"))
broad=module_from_spec(spec);spec.loader.exec_module(broad)
SRC="skynet-hs-multi-lexical-v1"
DST="skynet-hs-multi-metaembed-v1"
ROOT=Path("/opt/haystack/benchmark/results")
def main():
    report_path=ROOT/"metadata-embedding-v1-build.json"
    build=json.loads(report_path.read_text())
    assert build["source_unchanged"] and build["nonvector_hashes_equal"] and build["count"]==51810
    stores={i:OpenSearchDocumentStore(hosts="http://127.0.0.1:9200",index=i,embedding_dim=1024,use_ssl=False,verify_certs=False,create_index=False) for i in (SRC,DST)}
    counts={i:s.count_documents() for i,s in stores.items()}
    assert counts=={SRC:51810,DST:51810}
    bm=OpenSearchBM25Retriever(document_store=stores[SRC],top_k=10)
    vec={i:OpenSearchEmbeddingRetriever(document_store=s,top_k=10,efficient_filtering=True) for i,s in stores.items()}
    emb=HuggingFaceAPITextEmbedder(api_type="text_embeddings_inference",api_params={"url":"http://192.168.0.171:6381"},token=None,truncate=False)
    win=SentenceWindowRetriever(document_store=stores[SRC],window_size=1)
    join=DocumentJoiner(join_mode="reciprocal_rank_fusion",top_k=6)
    report={"counts":counts,"cases":[],"limitations":"Manual explicit filters; clue coverage is not semantic accuracy. Exact-only cases evaluated separately by broad retrieval; here both vector branches are compared on every query. No negative relevance threshold tested."}
    summary={p:{"clue_cases":0,"all_clues":0,"product_cases":0,"top_product":0,"unfiltered_product_cases":0,"unfiltered_top_product":0,"nonanchor_clue_cases":0,"nonanchor_all_clues":0,"ms":[]} for p in ("PLAIN_VECTOR","META_VECTOR","PLAIN_HYBRID","META_HYBRID")}
    start=time.monotonic()
    for i,line in enumerate(broad.DATA.strip().splitlines(),1):
        q,p,v,expected,clues,anchor=line.split("|")
        f=broad.filt(p,v); terms=[x.casefold() for x in clues.split(";") if x]
        e=emb.run(text=q)["embedding"]
        b=bm.run(query=q,filters=f,custom_query=broad.custom(f))["documents"]
        case={"id":i,"query":q,"filter":f,"anchor":anchor,"clues":terms,"expected_product":expected,"profiles":{}}
        cache={}
        for prefix,index in (("PLAIN",SRC),("META",DST)):
            t=time.perf_counter()
            vectors=vec[index].run(query_embedding=e,filters=f)["documents"]
            elapsed=(time.perf_counter()-t)*1000
            hybrid=join.run(documents=[copy.deepcopy(b),copy.deepcopy(vectors)])["documents"]
            for name,docs in ((prefix+"_VECTOR",vectors[:6]),(prefix+"_HYBRID",hybrid)):
                selected=[]
                for d in docs:
                    assert not p or d.meta.get("product")==p
                    assert not v or d.meta.get("version")==v
                    if d.id not in cache:
                        w=win.run(retrieved_documents=[d])["context_windows"]
                        assert len(w)==1
                        cache[d.id]=w[0]
                    selected.append({"id":d.id,"meta":d.meta,"score":d.score,"content":d.content,"window":cache[d.id]})
                alltext="\n".join(d["window"] for d in selected).casefold()
                found=[x for x in terms if x in alltext]
                top=docs[0].meta.get("product") if docs else None
                st=summary[name];st["ms"].append(elapsed)
                if terms:
                    st["clue_cases"]+=1;st["all_clues"]+=int(len(found)==len(terms))
                    if not anchor:st["nonanchor_clue_cases"]+=1;st["nonanchor_all_clues"]+=int(len(found)==len(terms))
                if expected:
                    st["product_cases"]+=1;st["top_product"]+=int(top==expected)
                    if not f:st["unfiltered_product_cases"]+=1;st["unfiltered_top_product"]+=int(top==expected)
                case["profiles"][name]={"selected":selected,"found_clues":found,"top_product":top,"vector_ms":round(elapsed,3)}
        report["cases"].append(case)
        brief={k:{"found":len(x["found_clues"]),"of":len(terms),"top":x["top_product"],"sources":[[d["meta"].get("file_name"),d["meta"].get("page_number")] for d in x["selected"][:2]]} for k,x in case["profiles"].items()}
        broad.emit("CASE",{"id":i,"q":q,"profiles":brief})
    for st in summary.values():
        times=st.pop("ms");st["median_vector_ms"]=round(statistics.median(times),3)
    deltas={}
    for suffix in ("VECTOR","HYBRID"):
        gains=[];losses=[];top_gains=[];top_losses=[]
        for c in report["cases"]:
            a=c["profiles"]["PLAIN_"+suffix];b=c["profiles"]["META_"+suffix]
            if len(b["found_clues"])>len(a["found_clues"]):gains.append(c["id"])
            if len(b["found_clues"])<len(a["found_clues"]):losses.append(c["id"])
            if c["expected_product"] and not c["filter"]:
                e=c["expected_product"]
                if a["top_product"]!=e and b["top_product"]==e:top_gains.append(c["id"])
                if a["top_product"]==e and b["top_product"]!=e:top_losses.append(c["id"])
        deltas[suffix]={"clue_gains":gains,"clue_losses":losses,"unfiltered_top_gains":top_gains,"unfiltered_top_losses":top_losses}
    assert {i:s.count_documents() for i,s in stores.items()}==counts
    report.update(summary=summary,deltas=deltas,seconds=round(time.monotonic()-start,2))
    out=ROOT/("compare-metadata-embedding-v1-"+datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d-%H%M%S-%f")+".json")
    out.write_text(json.dumps(report,ensure_ascii=False,indent=2,default=str)+"\n");out.chmod(0o600)
    broad.emit("SUMMARY",summary);broad.emit("DELTAS",deltas)
    broad.emit("FINAL",{"cases":len(report["cases"]),"seconds":report["seconds"],"evidence":str(out),"deployed":False,"llm_called":False})
if __name__=="__main__":main()
