#!/usr/bin/env python3
"""Read-only verification of wrapped identifier candidates against local indexed text.

Exact intact occurrence in the same product/version is corroboration, not proof
of the intended column in every view. No changes to the index.
"""
import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from opensearchpy import OpenSearch, helpers

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--audit",type=Path,default=Path("/opt/haystack/benchmark/identifier-audit-v1.json"))
    p.add_argument("--output",type=Path,default=Path("/opt/haystack/benchmark/identifier-verification-v1.json"))
    a=p.parse_args()
    audit=json.loads(a.audit.read_text())
    matches=audit["matches"]
    index=audit["index"]
    assert index=="skynet-hs-multi-v1" and audit["scanned"]==51810
    candidates={m["candidate"] for m in matches}
    affected={m["id"] for m in matches}
    keys={(m["product"],m["version"],m["candidate"]) for m in matches}
    intact=defaultdict(list)
    other=defaultdict(list)
    word=re.compile(r"(?<![\w$#])[A-Z][A-Z0-9_]*(?![\w$#])")
    client=OpenSearch(hosts=["http://127.0.0.1:9200"])
    scanned=0
    for hit in helpers.scan(client,index=index,query={"query":{"match_all":{}},"_source":["content","file_name","page_number","split_id","product","version"]},size=500):
        scanned+=1
        s=hit["_source"]
        text=s.get("content","")
        seen=set()
        for m in word.finditer(text):
            v=m[0]
            if v not in candidates or v in seen: continue
            seen.add(v)
            key=(s.get("product"),s.get("version"),v)
            ref={"file":s.get("file_name"),"page":s.get("page_number"),"split":s.get("split_id"),"id":hit["_id"],"excerpt":text[max(0,m.start()-70):m.end()+100]}
            target=intact[key] if key in keys else other[v]
            if len(target)<3: target.append(ref)
    assert scanned==audit["scanned"]==client.count(index=index)["count"]
    report=[]
    for m in matches:
        key=(m["product"],m["version"],m["candidate"])
        same=intact[key]
        cross=other[m["candidate"]]
        # Include intact occurrences in versions with their own wrapped candidates.
        cross=cross+[r for k,rr in intact.items() if k[2]==m["candidate"] and k[:2]!=key[:2] for r in rr]
        status="SAME_VERSION_INTACT" if same else "OTHER_VERSION_INTACT" if cross else "UNVERIFIED"
        report.append({**m,"status":status,"same_version_examples":same,"other_version_examples":cross[:3]})
    summary=Counter(m["status"] for m in report)
    print("===== IDENTIFIER VERIFICATION V1 =====")
    print("Chunks scanned:",scanned)
    print("Affected unique chunks:",len(affected))
    print("Occurrences:",len(report))
    print("Distinct identifiers:",len(candidates))
    print("Distinct product/version/identifier combinations:",len(keys))
    for status,n in summary.items():
        subset=[m for m in report if m["status"]==status]
        print(status,"occurrences=",n,"versioned_identifiers=",len({(m["product"],m["version"],m["candidate"]) for m in subset}))
    print("\n===== WITHOUT SAME-VERSION CORROBORATION =====")
    unresolved=sorted({(m["product"],m["version"],m["candidate"],m["status"]) for m in report if m["status"]!="SAME_VERSION_INTACT"})
    for row in unresolved: print(" | ".join(str(x) for x in row))
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps({"index":index,"scanned":scanned,"affected_chunks":len(affected),"summary":dict(summary),"matches":report},ensure_ascii=False,indent=2)+"\n")
    print("\nFull report:",a.output)
    print("VERIFICATION COMPLETED — no index writes; corroboration is not automatic approval")
if __name__=="__main__": main()
