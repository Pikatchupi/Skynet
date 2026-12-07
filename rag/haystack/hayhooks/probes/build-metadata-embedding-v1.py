#!/usr/bin/env python3
"""One bounded metadata-enrichment candidate. Preserve all source fields except embedding.
Default read-only preflight; --apply needs already-running GPU TEI. Never changes services.
"""
import argparse,copy,hashlib,json,math,time,urllib.request
from collections import Counter
from pathlib import Path
from haystack import Document
from haystack_integrations.components.embedders.huggingface_api import HuggingFaceAPIDocumentEmbedder
from opensearchpy import OpenSearch,helpers
SRC="skynet-hs-multi-lexical-v1"
DST="skynet-hs-multi-metaembed-v1"
TEI="http://192.168.0.171:6380"
FIELDS=["product","version","document_type","title"]
ROOT=Path("/opt/haystack/benchmark/results")
def emit(k,v):print(k,json.dumps(v,ensure_ascii=False,default=str),flush=True)
def digest(s):
    return hashlib.sha256(json.dumps(s,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()).hexdigest()
def valid(v):return isinstance(v,list) and len(v)==1024 and all(math.isfinite(x) for x in v) and any(v)
def cos(a,b):return sum(x*y for x,y in zip(a,b))/math.sqrt(sum(x*x for x in a)*sum(y*y for y in b))
def scan(c,index):
    return helpers.scan(c,index=index,query={"query":{"match_all":{}},"_source":True},size=128,scroll="10m")
def fingerprint(s):
    return digest({k:v for k,v in s.items() if k!="embedding"})
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--apply",action="store_true")
    args=parser.parse_args()
    c=OpenSearch("http://127.0.0.1:9200",timeout=120)
    count=c.count(index=SRC)["count"]
    assert count==51810
    assert not c.indices.exists(index=DST),"Target exists; inspect, never overwrite or delete"
    mapping=c.indices.get_mapping(index=SRC)[SRC]["mappings"]
    settings=c.indices.get_settings(index=SRC)[SRC]["settings"]["index"]
    flat=c.indices.get_settings(index=SRC,flat_settings=True)[SRC]["settings"]
    assert flat["index.knn.derived_source.enabled"]=="false"
    assert mapping["properties"]["embedding"]["dimension"]==1024
    assert mapping["properties"]["embedding"]["method"]["space_type"]=="cosinesimil"
    assert mapping["properties"]["content"]["fields"]["technical"]["analyzer"]=="skynet_technical"
    body={"settings":{"index":{"knn":True,"knn.derived_source.enabled":False,
        "number_of_shards":int(settings["number_of_shards"]),"number_of_replicas":int(settings["number_of_replicas"]),
        "analysis":copy.deepcopy(settings["analysis"])}},"mappings":mapping}
    emit("CONFIG",{"source":SRC,"target":DST,"count":count,"fields":FIELDS,"TEI":TEI,"batch_size":8,"truncate":False,"normalize":False})
    emit("DISK",c.cat.allocation(format="json"))
    hashes={}; original_vectors={}; missing=Counter(); samples={}
    t=time.monotonic()
    for h in scan(c,SRC):
        s=h["_source"]; ident=h["_id"]
        assert s.get("id")==ident and valid(s.get("embedding")) and s.get("content")
        hashes[ident]=fingerprint(s);original_vectors[ident]=digest(s["embedding"])
        for f in FIELDS:
            if not str(s.get(f) or "").strip():missing[f]+=1
        key=(s.get("product"),s.get("version"),s.get("document_type"))
        if key not in samples:samples[key]=s
    assert len(hashes)==count
    emit("PREFLIGHT",{"count":len(hashes),"missing_fields":dict(missing),"document_groups":len(samples),"seconds":round(time.monotonic()-t,2)})
    if not args.apply:
        print("PREFLIGHT ONLY; no GPU requests, no index writes.")
        return
    with urllib.request.urlopen(TEI+"/info",timeout=10) as r:info=json.load(r)
    emit("TEI_INFO",info)
    assert "bge-m3" in str(info.get("model_id","")).lower(),"Unexpected model"
    assert str(info.get("model_dtype","")).lower() in ("float16","f16","fp16"),"GPU dtype not confirmed"
    def embedder(fields):
        return HuggingFaceAPIDocumentEmbedder(api_type="text_embeddings_inference",api_params={"url":TEI},token=None,batch_size=8,truncate=False,normalize=False,progress_bar=False,meta_fields_to_embed=fields,embedding_separator="\n")
    # Sample same GPU without metadata to detect a changed model/configuration.
    sample=list(samples.values())
    plain=embedder([]).run(documents=[Document.from_dict(copy.deepcopy(s)) for s in sample])["documents"]
    similarity=[cos(s["embedding"],d.embedding) for s,d in zip(sample,plain)]
    assert len(plain)==len(sample) and all(valid(d.embedding) for d in plain)
    emit("PLAIN_CONTROL",{"n":len(sample),"min_cos":min(similarity),"mean_cos":sum(similarity)/len(similarity)})
    assert min(similarity)>.999,"Unexpected change in original embedding representation"
    enriched=embedder(FIELDS)
    trial=enriched.run(documents=[Document.from_dict(copy.deepcopy(s)) for s in sample[:8]])["documents"]
    assert len(trial)==len(sample[:8]) and all(valid(d.embedding) for d in trial)
    emit("ENRICHED_SAMPLE",{"n":len(trial),"cos_vs_original":[round(cos(s["embedding"],d.embedding),6) for s,d in zip(sample,trial)]})
    c.indices.create(index=DST,body=body)
    start=time.monotonic(); written=0; batch=[]
    def write(rows):
        nonlocal written
        docs=enriched.run(documents=[Document.from_dict(copy.deepcopy(h["_source"])) for h in rows])["documents"]
        assert len(docs)==len(rows)
        actions=[]
        for h,d in zip(rows,docs):
            assert d.id==h["_id"] and valid(d.embedding)
            s=dict(h["_source"]);s["embedding"]=d.embedding
            assert fingerprint(s)==hashes[h["_id"]]
            actions.append({"_op_type":"create","_index":DST,"_id":h["_id"],"_source":s})
        ok,errors=helpers.bulk(c,actions,raise_on_error=True)
        assert not errors and ok==len(rows)
        written+=ok
        if written%1024==0 or written==count:
            elapsed=time.monotonic()-start
            emit("PROGRESS",{"written":written,"total":count,"seconds":round(elapsed,2),"chunks_per_s":round(written/elapsed,2)})
    for h in scan(c,SRC):
        batch.append(h)
        if len(batch)==32:write(batch);batch=[]
    if batch:write(batch)
    c.indices.refresh(index=DST)
    assert written==count==c.count(index=DST)["count"]
    after={};changed=0
    for h in scan(c,DST):
        s=h["_source"];assert valid(s["embedding"])
        after[h["_id"]]=fingerprint(s)
        changed+=int(digest(s["embedding"])!=original_vectors[h["_id"]])
    assert after==hashes
    assert {h["_id"]:(fingerprint(h["_source"]),digest(h["_source"]["embedding"])) for h in scan(c,SRC)}=={i:(hashes[i],original_vectors[i]) for i in hashes}
    report={"source":SRC,"target":DST,"count":count,"fields":FIELDS,"missing_fields":dict(missing),"plain_control_min_cos":min(similarity),"changed_vectors":changed,"nonvector_hashes_equal":True,"source_unchanged":True,"seconds":round(time.monotonic()-start,2),"deployed":False}
    ROOT.mkdir(parents=True,exist_ok=True)
    out=ROOT/"metadata-embedding-v1-build.json";out.write_text(json.dumps(report,indent=2)+"\n");out.chmod(0o600)
    emit("VERIFIED",report|{"report":str(out)})
if __name__=="__main__":main()
