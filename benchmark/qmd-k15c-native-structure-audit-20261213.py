#!/usr/bin/env python3
"""K15-C: audit K15-B structure; compare native Markdown extraction modes.
No indexing, no custom PDF parser, no model downloads or package changes.
"""
import json
from pathlib import Path
import re
import sys
import time
import pymupdf
import pymupdf4llm

BASE=Path("/opt/haystack/experiments/qmd-structure")
PREV=BASE/"results-20261213-150327"
OUT=Path(sys.argv[1])
OUT.mkdir(parents=True,exist_ok=False)
LIB=Path("/opt/haystack/library")

def load(label):
    return json.loads((PREV/(label+".sections.json")).read_text())

# Audit the existing artifacts rather than repeating the layout benchmark.
for label in ("error","rollstat","mvcc","undostat"):
    sections=load(label)
    print("SECTION AUDIT",label,"sections",len(sections),
          "sum_section_chars",sum(len(s["text"]) for s in sections),
          "canonical_chars",len((PREV/(label+".md")).read_text()),flush=True)
    if label=="error":
        for s in sections:
            if "ORA-01552" in s["text"]:
                print("ORA-01552 OWNER",s["title"],flush=True)
                print(s["text"],flush=True)
    elif label in ("rollstat","undostat"):
        term="V$"+label.upper()
        matches=[s for s in sections if term in s["title"]]
        assert len(matches)==1
        sec=matches[0]
        rows=re.findall(r"(?m)^\|\s*\x60([A-Z][A-Z0-9_$#]*)\x60\s*\|",sec["text"])
        expected={
          "rollstat":"USN LATCH EXTENTS RSSIZE WRITES XACTS GETS WAITS OPTSIZE HWMSIZE SHRINKS WRAPS EXTENDS AVESHRINK AVEACTIVE STATUS CUREXT CURBLK CON_ID",
          "undostat":"BEGIN_TIME END_TIME UNDOTSN UNDOBLKS TXNCOUNT MAXQUERYLEN MAXQUERYID MAXCONCURRENCY UNXPSTEALCNT UNXPBLKRELCNT UNXPBLKREUCNT EXPSTEALCNT EXPBLKRELCNT EXPBLKREUCNT SSOLDERRCNT NOSPACEERRCNT ACTIVEBLKS UNEXPIREDBLKS EXPIREDBLKS TUNED_UNDORETENTION CON_ID",
        }[label].split()
        print("COLUMN ROW AUDIT",json.dumps({"case":label,"expected":len(expected),
            "observed":len(rows),"missing":sorted(set(expected)-set(rows)),
            "extra":sorted(set(rows)-set(expected)),"ordered_match":rows==expected}),flush=True)
        print("SECTION TAIL",sec["text"][-900:],flush=True)
        source=(PREV/(label+".source.txt")).read_text()
        i=source.find("CON_ID",source.find(term))
        if i>=0:
            print("SOURCE CON_ID WINDOW",source[max(0,i-100):i+1300],flush=True)

# Compare the two supported native extraction modes on the identical error sample.
# Use literal identifier matching only as an evaluation oracle, not as ingestion.
pdf=LIB/"oracle-db_19c_error-messages_E95938-07.pdf"
pattern=re.compile(r"(?m)^\s*(ORA-\d{5})\s*:")
heading=re.compile(r"(?m)^#{1,6}\s+[*_\x60 ]*(ORA-\d{5})\s*:")
with pymupdf.open(pdf) as original,pymupdf.open() as sample:
    sample.insert_pdf(original,from_page=2203,to_page=2205)
    src="\n".join(p.get_text() for p in sample)
    ids=list(dict.fromkeys(pattern.findall(src)))
    print("SOURCE ERROR IDENTIFIERS",ids,flush=True)
    old=load("error")
    observed=[m.group(1) for s in old if (m:=re.match(r"(ORA-\d{5})",s["title"]))]
    print("K15-B NATIVE SECTIONS",json.dumps({"count":len(observed),
        "missing_headings":sorted(set(ids)-set(observed))}),flush=True)
    for mode in ("layout","classic-font"):
        try:
            pymupdf4llm.use_layout(mode=="layout")
            t=time.monotonic()
            md=pymupdf4llm.to_markdown(sample,header=False,footer=False,use_ocr=False)
            seconds=time.monotonic()-t
            assert isinstance(md,str)
            (OUT/(mode+".md")).write_text(md)
            heads=heading.findall(md)
            print("NATIVE MARKDOWN",json.dumps({"mode":mode,"seconds":round(seconds,3),
                "chars":len(md),"heading_ids":heads,
                "missing_headings":sorted(set(ids)-set(heads)),
                "missing_in_text":[x for x in ids if x not in md]}),flush=True)
            print("MARKDOWN PAGE SAMPLE",mode,flush=True)
            print(md,flush=True)
        except Exception as e:
            print("MODE ERROR",mode,repr(e),flush=True)
    pymupdf4llm.use_layout(True)
print("OUTPUT",OUT,flush=True)
print("K15-C finished; headings and row audits are diagnostic, not full fidelity certification.")
