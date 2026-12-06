#!/usr/bin/env python3
"""Build a separate cosine index. No writes to original index; no TEI calls."""
import copy,json,hashlib,math,time
from pathlib import Path
from opensearchpy import OpenSearch,helpers
MAIN="skynet-hs-multi-v1"
TARGET="skynet-hs-multi-cosine-v1"
ROOT=Path("/opt/haystack/benchmark")
def main():
    c=OpenSearch(hosts=["http://127.0.0.1:9200"],timeout=120)
    assert c.count(index=MAIN)["count"]==51810
    if c.indices.exists(index=TARGET):
        raise RuntimeError("Target exists; inspect before retry. Nothing deleted.")
    mapping=copy.deepcopy(c.indices.get_mapping(index=MAIN)[MAIN]["mappings"])
    assert mapping["properties"]["embedding"]["dimension"]==1024
    mapping["properties"]["embedding"]={"type":"knn_vector","dimension":1024,"method":{"name":"hnsw","engine":"faiss","space_type":"cosinesimil"}}
    def canonical(s):
        return hashlib.sha256(json.dumps(s,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()).hexdigest()
    before={};norms=[]
    for h in helpers.scan(c,index=MAIN,query={"query":{"match_all":{}}},size=300):
        s=h["_source"];v=s["embedding"]
        assert len(v)==1024 and all(math.isfinite(x) for x in v)
        n=math.sqrt(sum(x*x for x in v));assert n>0
        norms.append(n)
        before[h["_id"]]=canonical(s)
    assert len(before)==51810
    print("SOURCE VERIFIED",len(before),"norm_min",min(norms),"norm_max",max(norms),"unit_norm",sum(abs(n-1)<.01 for n in norms),flush=True)
    c.indices.create(index=TARGET,body={"settings":{"index":{"knn":True,"number_of_shards":1,"number_of_replicas":1,"knn.derived_source.enabled":False}},"mappings":mapping})
    started=time.monotonic()
    def actions():
        for h in helpers.scan(c,index=MAIN,query={"query":{"match_all":{}}},size=300):
            assert canonical(h["_source"])==before[h["_id"]]
            yield {"_op_type":"create","_index":TARGET,"_id":h["_id"],"_source":h["_source"]}
    n=0
    for ok,result in helpers.streaming_bulk(c,actions(),chunk_size=200,raise_on_error=True,raise_on_exception=True):
        assert ok
        n+=1
        if n%5000==0:print("COPIED",n,flush=True)
    c.indices.refresh(index=TARGET)
    assert n==51810==c.count(index=TARGET)["count"]
    after={h["_id"]:canonical(h["_source"]) for h in helpers.scan(c,index=TARGET,query={"query":{"match_all":{}}},size=300)}
    assert before==after,"Target source differs"
    assert c.count(index=MAIN)["count"]==51810
    actual=c.indices.get_mapping(index=TARGET)[TARGET]["mappings"]["properties"]["embedding"]
    assert actual["method"]["space_type"]=="cosinesimil"
    (ROOT/"cosine-index-v1.json").write_text(json.dumps({"original":MAIN,"target":TARGET,"count":n,"mapping":actual,"source_hashes":before,"seconds":time.monotonic()-started},indent=2)+"\n")
    print("COSINE INDEX VERIFIED",n,"chunks",round(time.monotonic()-started,2),"s")
    print("ORIGINAL INDEX UNCHANGED")
if __name__=="__main__":main()
