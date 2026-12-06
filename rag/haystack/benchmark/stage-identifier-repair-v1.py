#!/usr/bin/env python3
"""Stage the approved dry-run transformations. Never writes to the main index."""
import hashlib,json,math,os,re,time
from pathlib import Path
from collections import defaultdict
from pypdf import PdfReader
from haystack import Document
from haystack.components.preprocessors import DocumentSplitter
from haystack.document_stores.types import DuplicatePolicy
from haystack_integrations.document_stores.opensearch import OpenSearchDocumentStore
from haystack_integrations.components.embedders.huggingface_api import HuggingFaceAPIDocumentEmbedder
from opensearchpy import OpenSearch,helpers

ROOT=Path("/opt/haystack")
BENCH=ROOT/"benchmark"
MAIN="skynet-hs-multi-v1"
STAGE="skynet-hs-identifier-repair-v1"
def digest(s):return hashlib.sha256(s.encode("utf-8")).hexdigest()

def main():
    plan_path=BENCH/"identifier-repair-plan-v1.json"
    plan=json.loads(plan_path.read_text())
    assert plan["index"]==MAIN and plan["before_count"]==51810
    assert len(plan["documents"])==6 and all(r["original_reproduced"] for r in plan["documents"])
    assert sum(e["count"] for r in plan["documents"] for e in r["edits"])==866
    manifest={r["file_name"]:r for r in json.loads((ROOT/"hs-multi-v1-manifest.json").read_text())}
    client=OpenSearch(hosts=["http://127.0.0.1:9200"])
    assert client.count(index=MAIN)["count"]==51810
    if client.indices.exists(index=STAGE):
        raise RuntimeError("Staging already exists; inspect before retrying. No deletion performed.")
    splitter=DocumentSplitter(split_by="word",split_length=300,split_overlap=50)
    # Prepare and verify every document before creating the staging index.
    prepared=[]
    for r in plan["documents"]:
        name=r["file"]
        path=ROOT/"library"/name
        row=manifest[name]
        assert hashlib.sha256(path.read_bytes()).hexdigest()==r["sha256"]==row["sha256"]
        edits=defaultdict(list)
        for e in r["edits"]:edits[e["page"]].append(e)
        original=[]; corrected=[]
        for i,page in enumerate(PdfReader(path).pages,1):
            s=page.extract_text() or ""
            original.append(s)
            for e in edits[i]:
                left,right=e["left"],e["right"]
                assert e["replacement"]==left+right and not re.search(r"\d$",e["replacement"])
                pat=re.compile(r"(?m)^[ \t]*"+re.escape(left)+r"[ \t]*\r?\n[ \t]*"+re.escape(right)+r"[ \t]*\r?\n(?=[ \t]*(?:NUMBER|VARCHAR2?|CHAR|NCHAR|NVARCHAR2|RAW|DATE|TIMESTAMP|CLOB|BLOB|INTEGER|FLOAT|DECIMAL)\b)")
                s,n=pat.subn(e["replacement"]+"\n",s)
                assert n==e["count"],(name,i,e)
            corrected.append(s)
        oldtext="\f".join(original);newtext="\f".join(corrected)
        assert digest(oldtext)==r["old_text_sha256"] and digest(newtext)==r["new_text_sha256"]
        old=splitter.run(documents=[Document(content=oldtext,meta=dict(row))])["documents"]
        new=splitter.run(documents=[Document(content=newtext,meta=dict(row))])["documents"]
        indexed={h["_id"]:digest(h["_source"]["content"]) for h in helpers.scan(client,index=MAIN,query={"query":{"term":{"file_name":name}},"_source":["content"]})}
        assert indexed=={d.id:digest(d.content) for d in old}
        assert len(new)==r["new_chunks"]==len(old)
        assert len({d.id for d in new})==len(new)
        assert len({d.meta["split_id"] for d in new})==len(new)
        assert len({d.meta["source_id"] for d in new})==1
        for d in new:
            d.meta["extractor"]="pypdf"
            d.meta["normalization"]="wrapped-sql-identifier-v1"
            d.meta["normalization_plan_sha256"]=hashlib.sha256(plan_path.read_bytes()).hexdigest()
        prepared.append((r,new,set(indexed)))
        print("PREPARED",name,"old",len(old),"new",len(new),"shared_ids",len(set(indexed)&{d.id for d in new}),flush=True)
    total=sum(len(ds) for _,ds,_ in prepared)
    assert total==7748
    store=OpenSearchDocumentStore(hosts="http://127.0.0.1:9200",index=STAGE,embedding_dim=1024,use_ssl=False,verify_certs=False)
    assert store.count_documents()==0
    embedder=HuggingFaceAPIDocumentEmbedder(api_type="text_embeddings_inference",api_params={"url":os.environ.get("TEI_URL","http://192.168.0.171:6380")},token=None,batch_size=8)
    started=time.monotonic()
    report=[]
    for r,docs,oldids in prepared:
        for i in range(0,len(docs),32):
            batch=docs[i:i+32]
            embedded=embedder.run(documents=batch)["documents"]
            assert len(embedded)==len(batch)
            assert all(d.embedding is not None and len(d.embedding)==1024 and all(math.isfinite(x) for x in d.embedding) and any(x!=0 for x in d.embedding) for d in embedded)
            assert store.write_documents(embedded,policy=DuplicatePolicy.FAIL)==len(batch)
        print("STAGED",r["file"],len(docs),flush=True)
        report.append({"file":r["file"],"old_ids":sorted(oldids),"new_ids":sorted(d.id for d in docs),"new_content_hashes":{d.id:digest(d.content) for d in docs}})
    client.indices.refresh(index=STAGE)
    assert store.count_documents()==total
    assert client.count(index=MAIN)["count"]==51810
    actual={h["_id"]:digest(h["_source"]["content"]) for h in helpers.scan(client,index=STAGE,query={"query":{"match_all":{}},"_source":["content"]})}
    expected={k:v for r in report for k,v in r["new_content_hashes"].items()}
    assert actual==expected and len(actual)==total
    target=BENCH/"identifier-stage-v1.json"
    target.write_text(json.dumps({"main":MAIN,"stage":STAGE,"main_count":51810,"stage_count":total,"plan_sha256":hashlib.sha256(plan_path.read_bytes()).hexdigest(),"documents":report},indent=2)+"\n")
    print("STAGING VERIFIED",total,"chunks",round(time.monotonic()-started,2),"s")
    print("REPORT",target)
    print("MAIN INDEX UNCHANGED")
if __name__=="__main__":main()
