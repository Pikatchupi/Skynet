#!/usr/bin/env python3
"""K16-B: full Oracle Reference conversion using validated native PyMuPDF.
Run in CT255's existing qmd-structure venv. Conversion only, no QMD/TEI changes.
K16-A paired pilot: flat/structured 4/4 completed each, 144.191/105.361s,
101284/98334 total tokens, 7803/3527 reasoning, 13/14 tool calls,
44342/38362 tool-result chars, no auxiliary calls. E02 40 columns both.
K15-F: 5/77 docs, 21/79 vectors, hybrid 5/5 both, full get -82%.
K15-D: ORA-01588 header missed; Error Messages conversion not promoted.
"""
from pathlib import Path
from collections import Counter
from itertools import groupby
import hashlib
import importlib.metadata
import json
import re
import sys
import time
import pymupdf

LIB=Path("/opt/haystack/library")
SOURCE="oracle-db_19c_reference_E96196-45.pdf"
SOURCE_SHA="cb30dd56f991452d09c6f8006fded5ce7d1049272ae322cdd3ed726b9c7e464d"
BASE=Path("/opt/haystack/experiments/qmd-structure")
OUT=Path(sys.argv[1]).resolve()
assert OUT.parent==BASE and OUT.name.startswith("full-reference-")
assert not OUT.exists()
assert importlib.metadata.version("pymupdf")=="2.2"
src=LIB/SOURCE
assert hashlib.sha256(src.read_bytes()).hexdigest()==SOURCE_SHA
OUT.mkdir()
bundles=OUT/"bundles"
bundles.mkdir()
def dump(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding="utf-8")
def say(*args):
    print(*args,flush=True)
# Source-only heading audit. Not used to build sections or edit text.
rx=re.compile(r"^\s*(\d+\.\d+)\s+([A-Z][A-Z0-9_$#]*)\s*$")
targets={
    "DBA_ROLLBACK_SEGS":[],
    "V$PARAMETER":[],
    "V$TRANSACTION":[],
    "V$ROLLSTAT":"USN LATCH EXTENTS RSSIZE WRITES XACTS GETS WAITS OPTSIZE HWMSIZE SHRINKS WRAPS EXTENDS AVESHRINK AVEACTIVE STATUS CUREXT CURBLK CON_ID".split(),
    "V$UNDOSTAT":"BEGIN_TIME END_TIME UNDOTSN UNDOBLKS TXNCOUNT MAXQUERYLEN MAXQUERYID MAXCONCURRENCY UNXPSTEALCNT UNXPBLKRELCNT UNXPBLKREUCNT EXPSTEALCNT EXPBLKRELCNT EXPBLKREUCNT SSOLDERRCNT NOSPACEERRCNT ACTIVEBLKS UNEXPIREDBLKS EXPIREDBLKS TUNED_UNDORETENTION CON_ID".split(),
}
with pymupdf.open(src) as doc:
    n=len(doc)
    assert n==2487
    expected=set()
    target_pages={k:[] for k in targets}
    for i,p in enumerate(doc):
        for line in p.get_text().splitlines():
            m=rx.fullmatch(line)
            if m:
                expected.add((m.group(1),m.group(2)))
                if m.group(2) in targets:
                    target_pages[m.group(2)].append(i)
    dump(OUT/"source-headings.json",sorted(expected))
    say("SOURCE",SOURCE,"pages",n,"audit_headings",len(expected),"targets",target_pages)
    say("START NATIVE FULL DOCUMENT CONVERSION")
    t=time.monotonic()
    cd=doc.to_chunks(max_tokens=400,min_tokens=120,table_mode="preserve",
                     respect_section_starts=True,header_footer_mode="exclude")
    say("CONVERSION_SECONDS",round(time.monotonic()-t,3))
    dump(OUT/"diagnostics.json",cd.diagnostics)
    say("DIAGNOSTICS",json.dumps(cd.diagnostics,default=str))
    chunks=cd.to_dicts(include_tagged=False)
    canonical=cd.text
    (OUT/"canonical.md").write_text(canonical,encoding="utf-8")
    assert "\n\n".join(c["text"] for c in chunks).strip()==canonical.strip(), "Native chunk reconstruction differs"
    say("CHUNKS",len(chunks),"canonical_chars",len(canonical),"sections",len(cd.sections),"tables",len(cd.tables))
    # Drop the overlapping parent Section.text representation. Each native
    # chunk belongs to a single owner; preserve all chunks in source order.
    records=[]
    manifest=[]
    covered=set()
    found=set()
    collisions=Counter()
    target_rows={k:[] for k in targets}
    for owner,items in groupby(chunks,key=lambda c:c["metadata"]["section_id"]):
        group=list(items)
        path=group[0]["metadata"]["section_path"] or []
        assert all((c["metadata"]["section_path"] or [])==path for c in group)
        body="\n\n".join(c["text"] for c in group)
        first=min(c["metadata"]["page_start"] for c in group)-1
        last=max(c["metadata"]["page_end"] for c in group)-1
        assert 0<=first<=last<n
        for c in group:
            covered.update(range(c["metadata"]["page_start"]-1,c["metadata"]["page_end"]))
        title=path[-1] if path else "Continuation of "+SOURCE
        m=rx.fullmatch(title)
        if m:
            found.add((m.group(1),m.group(2)))
        stable=hashlib.sha256(json.dumps([SOURCE,path,first],ensure_ascii=False).encode()).hexdigest()[:20]
        collisions[stable]+=1
        key=f"reference-{stable}-{collisions[stable]}.md"
        meta=dict(source=SOURCE,product="oracle",version="19c",pdf_index_start=first,
                  pdf_index_end=last,section=" > ".join(path))
        front="---\nqmd:\n  metadata:\n"+"".join("    "+k+": "+json.dumps(v,ensure_ascii=False)+"\n" for k,v in meta.items())+"---\n\n"
        md=front+"# "+title.replace("\n"," ")+"\n\n"+body.strip()+"\n"
        records.append(dict(key=key,markdown=md))
        manifest.append(dict(key=key,title=title,metadata=meta,chars=len(md),body_chars=len(body),
                             sha256=hashlib.sha256(md.encode()).hexdigest()))
        if m and m.group(2) in targets:
            name=m.group(2)
            rows=re.findall(r"(?m)^\|\s*\x60([A-Z][A-Z0-9_$#]*)\x60\s*\|",body)
            audit=dict(key=key,title=title,pages=[first,last],rows=rows,
                       expected_rows=targets[name],ordered_match=rows==targets[name] if targets[name] else None)
            target_rows[name].append(audit)
            (OUT/(name.replace("$","_")+".md")).write_text(md,encoding="utf-8")
    assert len({r["key"] for r in records})==len(records)
    # Bound bundle sizes below QMD 2.9.0 limits. Bundles are processor
    # inputs, not indexes. No document text rewritten by this adapter.
    shard=[]
    shard_bytes=64
    def flush():
        if not shard: return
        dest=bundles/("reference-%04d.json"%(len(list(bundles.glob("*.json")))+1))
        raw=json.dumps({"documents":shard},ensure_ascii=False).encode()
        assert len(raw)<8*1024*1024 and len(shard)<=500
        dest.write_bytes(raw)
        shard.clear()
    for r in records:
        size=len(json.dumps(r,ensure_ascii=False).encode())+2
        assert size<8*1024*1024-64,"oversized record"
        if len(shard)>=500 or shard_bytes+size>=8*1024*1024:
            flush()
            shard_bytes=64
        shard.append(r)
        shard_bytes+=size
    flush()
    dump(OUT/"manifest.json",manifest)
    dump(OUT/"heading-audit.json",{"missing":sorted(expected-found),"extra":sorted(found-expected)})
    dump(OUT/"target-audit.json",target_rows)
    missing_pages=sorted(set(range(n))-covered)
    # Audit every uncovered page against native PDF text; do not silently
    # equate page-range coverage with complete content fidelity.
    uncovered_text=[{"page":i,"chars":len(doc[i].get_text().strip())} for i in missing_pages]
    dump(OUT/"uncovered-pages.json",uncovered_text)
    summary=dict(source=SOURCE,source_sha256=SOURCE_SHA,pages=n,records=len(records),
                 bundles=len(list(bundles.glob("*.json"))),canonical_chars=len(canonical),
                 body_chars=sum(r["body_chars"] for r in manifest),
                 markdown_chars=sum(r["chars"] for r in manifest),
                 audit_source_headings=len(expected),audit_matched_headings=len(expected&found),
                 audit_missing_headings=len(expected-found),audit_extra_headings=len(found-expected),
                 pages_in_chunk_ranges=len(covered),uncovered_pages=len(missing_pages),
                 uncovered_nonempty=sum(r["chars"]>0 for r in uncovered_text),
                 target_pages=target_pages)
    dump(OUT/"summary.json",summary)
    say("SUMMARY",json.dumps(summary,ensure_ascii=False))
    say("TARGET AUDIT",json.dumps(target_rows,ensure_ascii=False))
    say("MISSING HEADINGS SAMPLE",sorted(expected-found)[:30])
    say("UNCOVERED PAGES SAMPLE",uncovered_text[:20])
    say("OUTPUT",OUT)
    say("CONVERSION COMPLETE; audit required before indexing. No QMD changes.")
