#!/usr/bin/env python3
"""Frozen finalist validation: source-aware lexical evidence, not semantic acceptance."""
import argparse, gzip, hashlib, json, re, statistics, time, subprocess
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from haystack_integrations.document_stores.opensearch import OpenSearchDocumentStore
from haystack_integrations.components.retrievers.opensearch import OpenSearchBM25Retriever, OpenSearchEmbeddingRetriever
from haystack_integrations.components.embedders.huggingface_api import HuggingFaceAPITextEmbedder
from haystack.components.retrievers import SentenceWindowRetriever
from haystack.components.joiners import DocumentJoiner

PROFILES=[
    ("F1","OO",3,3,1,"union"),
    ("F2","OO",1,5,2,"union"),
    ("F3","EO",10,5,2,"union"),
    ("F4","EE",5,10,1,"union"),
    ("F5","OO",5,5,1,"rrf"),
]
def norm(s): return re.sub(r"\s+"," ",s).casefold()
def exact(s): return re.compile(r"(?<![\w$])"+re.escape(norm(s))+r"(?![\w$])")
def score(q, contexts):
    a=exact(q["anchor"])
    found=False
    for c in contexts:
        s=norm(c["text"])
        if a.search(s): found=True
        if q["negative"]: continue
        if q["id"]=="V087":
            s=re.sub(r"estd_pga_cache_hit_perce\s+ntage","estd_pga_cache_hit_percentage",s)
        if q["id"]=="V021":
            # Original quota term was found in the neighboring ORA-01953.
            terms=["privileges","allocate an extent"]
        else: terms=q["terms"]
        is_ora=q["anchor"].startswith("ORA-") and q["group"]=="log"
        if is_ora and "_error-messages_" not in c["meta"].get("file_name",""): continue
        for m in a.finditer(s):
            excerpt=s[m.start():m.start()+6500]
            if is_ora:
                # Do not let a neighboring error supply Cause/Action.
                following=re.search(r"\bora-\d{5}\s*:",excerpt[len(q["anchor"]):])
                if following: excerpt=excerpt[:len(q["anchor"])+following.start()]
                if not re.search(r"\bcause\s*:",excerpt) or not re.search(r"\baction\s*:",excerpt): continue
                # A nonempty action, not merely a heading at the chunk boundary.
                if len(re.split(r"\baction\s*:",excerpt,maxsplit=1)[1].strip())<15: continue
            else:
                excerpt=excerpt[:2600]
            if all(exact(t).search(excerpt) for t in terms):
                return "EVIDENCE_CANDIDATE",c["meta"].get("file_name"),c["id"]
    if q["negative"]: return ("NEGATIVE_ANCHOR_FOUND" if found else "NEGATIVE_NO_ANCHOR"),None,None
    return ("PARTIAL" if found else "MISS"),None,None

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--tei-url",default="http://192.168.0.171:6380")
    p.add_argument("--index",choices=["skynet-hs-multi-v1","skynet-hs-multi-cosine-v1"],default="skynet-hs-multi-v1")
    p.add_argument("--label",choices=["gpu","cpu"],required=True)
    p.add_argument("--preflight",type=Path,default=Path("/opt/haystack/benchmark/validation-v1-preflight.json"))
    args=p.parse_args()
    base=Path(__file__).parent/"datasets"
    cases=[q for group in ("logs","semantic","identifiers") for q in json.loads((base/f"validation-v1-{group}.json").read_text())]
    pf=json.loads(args.preflight.read_text())
    assert len(cases)==100 and len({q["id"] for q in cases})==100
    for q,r in zip(cases,pf["cases"],strict=True):
        assert all(q[k]==r[k] for k in q),q["id"]
    assert Counter(r["status"] for r in pf["cases"])=={"CANDIDATE_EVIDENCE":89,"REVIEW_TERMS":1,"ABSENT_IN_SCANNED_TEXT":9,"PRODUCT_VERSION_NOT_IN_LIBRARY":1}
    store=OpenSearchDocumentStore(hosts="http://127.0.0.1:9200",index=args.index,embedding_dim=1024,use_ssl=False,verify_certs=False)
    assert store.count_documents()==51810
    bm=OpenSearchBM25Retriever(document_store=store,top_k=10)
    vec=OpenSearchEmbeddingRetriever(document_store=store,top_k=10,efficient_filtering=True)
    emb=HuggingFaceAPITextEmbedder(api_type="text_embeddings_inference",api_params={"url":args.tei_url},token=None,truncate=False)
    win=SentenceWindowRetriever(document_store=store,window_size=1)
    join=DocumentJoiner(join_mode="reciprocal_rank_fusion",weights=[.5,.5],top_k=5)
    emb.run(text="Database administration")
    root=Path("/opt/haystack/benchmark/results")/("validation-v1-"+("cosine-" if args.index=="skynet-hs-multi-cosine-v1" else "")+args.label+"-"+datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
    root.mkdir(parents=True)
    commit=subprocess.check_output(["git","-C",str(base),"rev-parse","HEAD"],text=True).strip()
    (root/"config.json").write_text(json.dumps({"commit":commit,"label":args.label,"tei_url":args.tei_url,"profiles":PROFILES,"preflight_sha256":hashlib.sha256(args.preflight.read_bytes()).hexdigest(),"metric":"bounded-evidence-v1","index":args.index,"chunks":51810},indent=2))
    results=defaultdict(list)
    started=time.perf_counter()
    print("===== VALIDATION V1",args.label,"=====",root,flush=True)
    with gzip.open(root/"contexts.jsonl.gz","wt",encoding="utf-8") as cf, (root/"evaluations.jsonl").open("w") as rf:
        for q in cases:
            filt={"operator":"AND","conditions":[{"field":"meta.product","operator":"==","value":q["product"]},{"field":"meta.version","operator":"==","value":q["version"]}]}
            statuses=[]
            for name,lang,kb,kv,radius,mode in PROFILES:
                t=time.perf_counter()
                bq=q["english"] if lang in ("EO","EE") else q["original"]
                vq=q["english"] if lang=="EE" else q["original"]
                # Retrieve depth 10 exactly as in the screening, independently per request.
                a=bm.run(query=bq,filters=filt)["documents"]
                e=emb.run(text=vq)["embedding"]
                b=vec.run(query_embedding=e,filters=filt)["documents"]
                if mode=="rrf": docs=join.run(documents=[a,b])["documents"]
                else: docs=list({d.id:d for d in a[:kb]+b[:kv]}.values())
                retrieval_ms=(time.perf_counter()-t)*1000
                contexts=[]
                # Single-anchor expansion provides auditable provenance.
                # This instrumentation differs from the original bulk expansion.
                for d in docs:
                    for text in win.run(retrieved_documents=[d],window_size=radius)["context_windows"]:
                        contexts.append({"id":d.id,"meta":d.meta,"text":text,"score":d.score})
                elapsed=(time.perf_counter()-t)*1000
                wrong=sum(d.meta.get("product")!=q["product"] or d.meta.get("version")!=q["version"] for d in docs)
                status,source,anchor_id=score(q,contexts)
                if wrong: status="WRONG_VERSION"
                row={"query_id":q["id"],"profile":name,"group":q["group"],"negative":q["negative"],"status":status,"source":source,"anchor_id":anchor_id,"wrong":wrong,"hits":len(docs),"words":sum(len(c["text"].split()) for c in contexts),"retrieval_ms":retrieval_ms,"instrumented_ms":elapsed}
                results[name].append(row)
                rf.write(json.dumps(row)+"\n")
                cf.write(json.dumps({"query_id":q["id"],"profile":name,"contexts":contexts},ensure_ascii=False)+"\n")
                statuses.append(name+":"+status)
            print(q["id"]," ".join(statuses),flush=True)
    def p95(xs):
        xs=sorted(xs);return xs[(95*len(xs)+99)//100-1]
    summary={}
    for name,rows in results.items():
        pos=[r for r in rows if not r["negative"]]
        neg=[r for r in rows if r["negative"]]
        s={"positive":dict(Counter(r["status"] for r in pos)),"negative":dict(Counter(r["status"] for r in neg)),"wrong":sum(r["wrong"] for r in rows),"avg_words":round(statistics.mean(r["words"] for r in pos)),"p95_retrieval_ms":round(p95([r["retrieval_ms"] for r in pos]),2),"p95_instrumented_ms":round(p95([r["instrumented_ms"] for r in pos]),2),"pending":[r["query_id"] for r in pos if r["status"]!="EVIDENCE_CANDIDATE"]}
        summary[name]=s
        print(name,json.dumps(s))
    (root/"summary.json").write_text(json.dumps(summary,indent=2))
    assert sum(map(len,results.values()))==500
    print("500 EVALUATIONS COMPLETED",round(time.perf_counter()-started,2),"s",root)
    print("Evidence candidates only; negative no-anchor is NOT validated abstention.")
if __name__=="__main__": main()
