#!/usr/bin/env python3
"""Replace exactly the six staged documents, preserving a durable rollback.
Requires --apply or --rollback; default is read-only preflight.
Run with no concurrent ingestion or retrieval clients.
"""
import argparse,gzip,hashlib,json,math,os
from pathlib import Path
from opensearchpy import OpenSearch,helpers
ROOT=Path("/opt/haystack")
BENCH=ROOT/"benchmark"
MAIN="skynet-hs-multi-v1"
STAGE="skynet-hs-identifier-repair-v1"
STATE=ROOT/"hs-multi-v1-state.json"
BACKUP=ROOT/"hs-identifier-repair-v1-rollback.json.gz"
def digest(s):return hashlib.sha256(s.encode("utf-8")).hexdigest()
def save(path,data):
    tmp=path.with_name(path.name+".tmp")
    with tmp.open("w") as f:
        json.dump(data,f,ensure_ascii=False,indent=2);f.write("\n");f.flush();os.fsync(f.fileno())
    os.replace(tmp,path)
def scan(client,index,query):
    return {h["_id"]:h["_source"] for h in helpers.scan(client,index=index,query={"query":query},size=300)}
def get(client,index,ids):
    result={}
    ids=sorted(ids)
    for i in range(0,len(ids),300):
        for d in client.mget(index=index,body={"ids":ids[i:i+300]})["docs"]:
            if d.get("found"):result[d["_id"]]=d["_source"]
    return result
def bulk(client,actions):
    n,errors=helpers.bulk(client,actions,chunk_size=200,raise_on_error=True,raise_on_exception=True)
    assert not errors
    client.indices.refresh(index=MAIN)
    return n
def main():
    p=argparse.ArgumentParser(description=__doc__)
    mode=p.add_mutually_exclusive_group()
    mode.add_argument("--apply",action="store_true")
    mode.add_argument("--rollback",action="store_true")
    a=p.parse_args()
    client=OpenSearch(hosts=["http://127.0.0.1:9200"])
    if a.rollback:
        with gzip.open(BACKUP,"rt") as f:b=json.load(f)
        assert b["main"]==MAIN
        assert client.indices.get(index=MAIN)[MAIN]["settings"]["index"]["uuid"]==b["uuid"]
        old=b["old"];new=b["new_ids"]
        current=get(client,MAIN,old)
        assert all(current[k]==old[k] for k in current),"Unexpected old content"
        existing_new=get(client,MAIN,new)
        assert all(digest(v["content"])==b["new_hashes"][k] for k,v in existing_new.items())
        missing=set(old)-set(current)
        assert bulk(client,({"_op_type":"create","_index":MAIN,"_id":k,"_source":old[k]} for k in missing))==len(missing) if missing else True
        assert get(client,MAIN,old)==old
        if existing_new:
            assert bulk(client,({"_op_type":"delete","_index":MAIN,"_id":k} for k in existing_new))==len(existing_new)
        assert client.count(index=MAIN)["count"]==51810
        assert not get(client,MAIN,new)
        save(STATE,b["state"])
        print("ROLLBACK VERIFIED — staging and backup preserved")
        return
    stage=json.loads((BENCH/"identifier-stage-v1.json").read_text())
    planpath=BENCH/"identifier-repair-plan-v1.json"
    assert stage["main"]==MAIN and stage["stage"]==STAGE
    assert stage["plan_sha256"]==hashlib.sha256(planpath.read_bytes()).hexdigest()
    cmp=json.loads((BENCH/"identifier-stage-comparison-v1.json").read_text())
    assert cmp["main"]==MAIN and cmp["stage"]==STAGE and len(cmp["cases"])==570
    cases=cmp["cases"]
    assert sum(r["kind"]=="identifier" for r in cases)==558
    assert all(r[STAGE]["union_window"] for r in cases if r["kind"]=="identifier")
    for r in cases:
        for metric in ("bm25_top1","bm25_top10","vector_top10","union_window"):
            assert not r[MAIN][metric] or r[STAGE][metric],(r["query"],metric)
    assert client.count(index=MAIN)["count"]==51810
    assert client.count(index=STAGE)["count"]==7748
    state=json.loads(STATE.read_text())
    assert sum(x["indexed"] for x in state.values())==51810 and len(state)==44
    names=[r["file"] for r in stage["documents"]]
    old=scan(client,MAIN,{"terms":{"file_name":names}})
    new=scan(client,STAGE,{"match_all":{}})
    oldids={k for r in stage["documents"] for k in r["old_ids"]}
    hashes={k:v for r in stage["documents"] for k,v in r["new_content_hashes"].items()}
    assert len(old)==len(new)==7748 and set(old)==oldids and set(new)==set(hashes)
    assert not set(old)&set(new)
    assert not get(client,MAIN,new),"New ID collision in main"
    for r in stage["documents"]:
        name=r["file"]
        assert state[name]["complete"] and state[name]["indexed"]==len(r["old_ids"])
        assert all(old[k]["file_name"]==name for k in r["old_ids"])
        assert all(new[k]["file_name"]==name and new[k]["sha256"]==state[name]["sha256"] for k in r["new_ids"])
    for k,s in new.items():
        assert digest(s["content"])==hashes[k]
        assert s["normalization_plan_sha256"]==stage["plan_sha256"]
        e=s["embedding"]
        assert len(e)==1024 and all(math.isfinite(x) for x in e) and any(e)
    print("PREFLIGHT VERIFIED: old=7748 new=7748 unaffected=44062 no ID collisions",flush=True)
    if not a.apply:
        print("READ ONLY — use --apply only with exclusive maintenance access")
        return
    if BACKUP.exists() or BACKUP.with_name(BACKUP.name+".tmp").exists():
        raise RuntimeError("Rollback file exists; inspect previous attempt before proceeding")
    uuid=client.indices.get(index=MAIN)[MAIN]["settings"]["index"]["uuid"]
    backup={"main":MAIN,"uuid":uuid,"state":state,"old":old,"new_ids":sorted(new),"new_hashes":hashes,"plan_sha256":stage["plan_sha256"]}
    temp=BACKUP.with_name(BACKUP.name+".tmp")
    with gzip.open(temp,"wt") as f:json.dump(backup,f,ensure_ascii=False)
    with temp.open("rb") as f:os.fsync(f.fileno())
    with gzip.open(temp,"rt") as f:assert json.load(f)==backup
    os.replace(temp,BACKUP)
    print("ROLLBACK SAVED",BACKUP,flush=True)
    try:
        assert bulk(client,({"_op_type":"create","_index":MAIN,"_id":k,"_source":v} for k,v in new.items()))==7748
        assert client.count(index=MAIN)["count"]==59558
        assert get(client,MAIN,new)==new,"Copied staging differs"
        print("NEW CONTENT VERIFIED BEFORE OLD DELETE",flush=True)
        assert bulk(client,({"_op_type":"delete","_index":MAIN,"_id":k} for k in old))==7748
        assert client.count(index=MAIN)["count"]==51810
        assert scan(client,MAIN,{"terms":{"file_name":names}})==new
        assert not get(client,MAIN,old)
        for name in names:
            state[name]["extractor"]="pypdf"
            state[name]["normalization"]="wrapped-sql-identifier-v1"
            state[name]["normalization_plan_sha256"]=stage["plan_sha256"]
        save(STATE,state)
        print("REPAIR COMMITTED — 51810 chunks; staging and rollback preserved")
    except BaseException:
        print("REPAIR INTERRUPTED — do not rerun --apply; inspect and use --rollback if appropriate",flush=True)
        raise
if __name__=="__main__":main()
