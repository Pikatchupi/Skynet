#!/usr/bin/env python3
"""K16-C: read-only audit of K16-B full Reference conversion.
K16-B actual: 2487 pages, 528.342s conversion, 829.4 MiB peak,
5621 records / 12 bundles, 3393 tables, 2987/3004 headings,
one uncovered nonempty page (zero-based 2436).
Do not reconvert, edit documents, or index anything.
"""
import hashlib
import json
from pathlib import Path
import re
import sys
import pymupdf

root=Path(sys.argv[1])
src=Path("/opt/haystack/library/oracle-db_19c_reference_E96196-45.pdf")
def load(p):
    return json.loads(p.read_text())
def say(*args):
    print(*args,flush=True)
summary=load(root/"summary.json")
assert summary["pages"]==2487 and summary["records"]==5621
assert hashlib.sha256(src.read_bytes()).hexdigest()==summary["source_sha256"]
manifest=load(root/"manifest.json")
bykey={r["key"]:r for r in manifest}
assert len(bykey)==len(manifest)==5621
records={}
for p in sorted((root/"bundles").glob("*.json")):
    for r in load(p)["documents"]:
        k=r["key"]
        assert k not in records
        assert hashlib.sha256(r["markdown"].encode()).hexdigest()==bykey[k]["sha256"],k
        records[k]=r["markdown"]
assert records.keys()==bykey.keys()
say("BUNDLE INTEGRITY",len(records),"verified records")
missing=[tuple(x) for x in load(root/"heading-audit.json")["missing"]]
assert len(missing)==17
canonical=(root/"canonical.md").read_text()
assert len(canonical)==summary["canonical_chars"]
rx=re.compile(r"^\s*(\d+\.\d+)\s+([A-Z][A-Z0-9_$#]*)\s*$")
locations={x:[] for x in missing}
with pymupdf.open(src) as doc:
    for i,p in enumerate(doc):
        for line in p.get_text().splitlines():
            m=rx.fullmatch(line)
            if m and m.groups() in locations:
                locations[m.groups()].append(i)
    for section,name in missing:
        pages=locations[(section,name)]
        assert pages,(section,name)
        say("\n===== MISSING OWNER",section,name,"PDF INDEX",pages,"=====")
        # Match numbered headings with or without Markdown emphasis.
        # Audit only; preserve identifiers with underscores and $ intact.
        heading=re.compile(r"(?m)^[ \t#*\x60_]*"+re.escape(section)+r"[ \t*\x60_]+(?:\n[ \t#*\x60_]*)?"+re.escape(name)+r"(?=[ \t*\x60_]*$)")
        literal=re.compile(r"(?<![A-Z0-9_$#])"+re.escape(name)+r"(?![A-Z0-9_$#])")
        canonical_hits=list(heading.finditer(canonical))
        say("CANONICAL NUMBERED HEADING HITS",len(canonical_hits))
        for m in canonical_hits[:2]:
            say("CANONICAL PREVIEW",canonical[max(0,m.start()-100):m.end()+350].replace("\n"," | "))
        candidates=[]
        for k,r in bykey.items():
            meta=r["metadata"]
            if not any(meta["pdf_index_start"]<=p<=meta["pdf_index_end"] for p in pages):
                continue
            body=records[k].split("---\n",2)[-1]
            hs=list(heading.finditer(body))
            ls=list(literal.finditer(body))
            candidates.append((k,r,body,hs,ls))
        say("PAGE-OVERLAPPING RECORDS",len(candidates))
        for k,r,body,hs,ls in candidates:
            if not ls:
                continue
            say("OWNER",json.dumps({"key":k,"title":r["title"],"pages":[r["metadata"]["pdf_index_start"],r["metadata"]["pdf_index_end"]],"heading_hits":len(hs),"identifier_hits":len(ls),"chars":len(body)},ensure_ascii=False))
            m=hs[0] if hs else ls[0]
            say("BODY PREVIEW",body[max(0,m.start()-130):m.end()+420].replace("\n"," | "))
        if not any(c[4] for c in candidates):
            say("NO IDENTIFIER IN PAGE-OVERLAPPING RECORDS")
        if name=="V$PARAMETER":
            for k,r,body,hs,ls in candidates:
                if ls:
                    say("V$PARAMETER CANDIDATE FULL BODY",k)
                    say(body[:18000])
            for i in pages:
                say("V$PARAMETER SOURCE PAGE",i)
                say(doc[i].get_text())
                if i+1<len(doc):
                    say("V$PARAMETER NEXT SOURCE PAGE",i+1)
                    say(doc[i+1].get_text())
    for item in load(root/"uncovered-pages.json"):
        i=item["page"]
        say("\n===== UNCOVERED PAGE",i,"=====")
        say(repr(doc[i].get_text()))
        say("IMAGES",len(doc[i].get_images()),"DRAWINGS",len(doc[i].get_drawings()))
        for r in manifest:
            m=r["metadata"]
            if m["pdf_index_end"]==i-1 or m["pdf_index_start"]==i+1:
                say("NEIGHBOR",r["title"],m["pdf_index_start"],m["pdf_index_end"])
say("\nAUDIT COMPLETE; no conversion or index changes.")
