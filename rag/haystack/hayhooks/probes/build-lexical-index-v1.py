#!/usr/bin/env python3
"""Build a separate lexical candidate using existing source documents and vectors.
No service changes, model inference, deletes or writes to the original index.
Default is preflight; --apply explicitly creates the candidate.
"""
import argparse, copy, hashlib, json, math, time
from pathlib import Path
from opensearchpy import OpenSearch, helpers

SRC="skynet-hs-multi-cosine-v1"
DST="skynet-hs-multi-lexical-v1"
PATTERN=r"(?U)[\p{L}\p{N}_]+(?:[-.$/@][\p{L}\p{N}_]+)*[+#]*|--[\p{L}\p{N}_-]+"
ROOT=Path("/opt/haystack/benchmark/results")

def canonical(s):
    return hashlib.sha256(json.dumps(s,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()).hexdigest()

def fingerprints(c,idx):
    result={}
    for h in helpers.scan(c,index=idx,query={"query":{"match_all":{}},"_source":True},size=300):
        s=h["_source"]
        v=s.get("embedding",[])
        if len(v)!=1024 or not all(math.isfinite(x) for x in v) or not any(v):
            raise RuntimeError("Missing or invalid source vector: "+h["_id"])
        result[h["_id"]]=canonical(s)
    return result

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--apply",action="store_true")
    args=p.parse_args()
    c=OpenSearch("http://127.0.0.1:9200",timeout=120)
    count=c.count(index=SRC)["count"]
    assert count==51810, "Corpus differs from verified checkpoint"
    if c.indices.exists(index=DST):
        raise SystemExit("Candidate already exists; inspect it. Nothing deleted.")
    mapping=copy.deepcopy(c.indices.get_mapping(index=SRC)[SRC]["mappings"])
    props=mapping["properties"]
    assert props["embedding"]["dimension"]==1024
    assert props["embedding"]["method"]["space_type"]=="cosinesimil"
    assert props["content"]["type"]=="text" and props["title"]["type"]=="keyword"
    settings=c.indices.get_settings(index=SRC)[SRC]["settings"]["index"]
    # Flat settings avoid ambiguity between scalar knn and nested settings.
    flat=c.indices.get_settings(index=SRC,flat_settings=True)[SRC]["settings"]
    derived=flat.get("index.knn.derived_source.enabled")
    print("SOURCE_DERIVED_SOURCE_SETTING",repr(derived),flush=True)
    assert str(derived).lower()=="false", "Check original vector source settings; refusing to assume vectors are stored"
    analysis=copy.deepcopy(settings.get("analysis",{}))
    analysis.setdefault("tokenizer",{})["skynet_technical_tokenizer"]={"type":"pattern","pattern":PATTERN,"group":0}
    analysis.setdefault("filter",{})["skynet_stop_es"]={"type":"stop","stopwords":"_spanish_"}
    analysis.setdefault("analyzer",{}).update({
        "skynet_technical":{"type":"custom","tokenizer":"skynet_technical_tokenizer","filter":["lowercase"]},
        "skynet_technical_es":{"type":"custom","tokenizer":"skynet_technical_tokenizer","filter":["lowercase","skynet_stop_es"]},
        "skynet_standard_es":{"type":"custom","tokenizer":"standard","filter":["lowercase","skynet_stop_es"]}
    })
    props["content"].setdefault("fields",{})["technical"]={"type":"text","analyzer":"skynet_technical"}
    for f in ("title","file_name","document_type"):
        assert props[f]["type"]=="keyword"
        props[f].setdefault("fields",{})["text"]={"type":"text","analyzer":"skynet_technical"}
    # Keep original content analyzer, all metadata and exact vector mapping.
    body={"settings":{"index":{"knn":True,"knn.derived_source.enabled":False,
        "number_of_shards":int(settings["number_of_shards"]),
        "number_of_replicas":int(settings["number_of_replicas"]),"analysis":analysis}},"mappings":mapping}
    print("SOURCE",SRC,count,"TARGET",DST,flush=True)
    print("DISK",json.dumps(c.cat.allocation(format="json")),flush=True)
    print("PROPOSED_ANALYSIS",json.dumps(analysis,ensure_ascii=False),flush=True)
    print("VECTOR_MAPPING",json.dumps(props["embedding"]),flush=True)
    if not args.apply:
        print("PREFLIGHT ONLY — no changes. Inspect disk and settings before --apply.")
        return
    t=time.monotonic()
    before=fingerprints(c,SRC)
    assert len(before)==count
    c.indices.create(index=DST,body=body)
    checks=[
        ("ORA-01552 V$ROLLSTAT",["ora-01552","v$rollstat"]),
        ("rdisp/wp_no_dia PA0007-ZTERF",["rdisp/wp_no_dia","pa0007-zterf"]),
        ("C++ C# --no-cache 19.28.0.0",["c++","c#","--no-cache","19.28.0.0"])
    ]
    for sample,expected in checks:
        tokens=[x["token"] for x in c.indices.analyze(index=DST,body={"analyzer":"skynet_technical","text":sample})["tokens"]]
        assert tokens==expected,(sample,tokens)
    result=c.reindex(body={"source":{"index":SRC},"dest":{"index":DST,"op_type":"create"}},wait_for_completion=False)
    task=result["task"]
    print("REINDEX_TASK",task,flush=True)
    while True:
        status=c.tasks.get(task_id=task)
        if status.get("completed"):
            if status.get("error"): raise RuntimeError(status["error"])
            response=status["response"]
            break
        progress=status.get("task",{}).get("status",{})
        print("PROGRESS",progress.get("created"),"/",progress.get("total"),flush=True)
        time.sleep(10)
    print("REINDEX_RESULT",json.dumps(response),flush=True)
    assert not response.get("failures") and not response.get("timed_out") and response["created"]==count
    c.indices.refresh(index=DST)
    assert c.count(index=DST)["count"]==count
    after=fingerprints(c,DST)
    assert before==after,"Source data or vectors differ"
    assert fingerprints(c,SRC)==before,"Original source changed"
    ROOT.mkdir(parents=True,exist_ok=True)
    report={"source":SRC,"target":DST,"count":count,"source_and_target_hashes_equal":True,
            "seconds":round(time.monotonic()-t,2),"mapping":mapping,"analysis":analysis,"reindex":response}
    output=ROOT/"lexical-index-v1-build.json"
    output.write_text(json.dumps(report,indent=2)+"\n")
    print("LEXICAL INDEX VERIFIED",json.dumps({"count":count,"seconds":report["seconds"],"report":str(output)}),flush=True)
    print("ORIGINAL INDEX UNCHANGED — no deployment; relevance not yet validated.")

if __name__=="__main__":
    main()
