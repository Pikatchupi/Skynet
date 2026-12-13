#!/usr/bin/env python3
"""K15-B: bounded native PyMuPDF 2.2 layout/section probe; no QMD changes.

K14-B baseline: 6/6 completed, zero auxiliary compressions; provisional
functional 4 PASS (L03 provisional), 2 PARTIAL. L04 109.727s, 120001
tokens, 6 model calls. K13-H 83/83; candidate store SHA256
3601654db4fb43b107b2989d384813cf5c84603fe29a4d6cf93836fb36e270d2.
K14-A incorrectly claimed UNDOSTAT absent; K14-B audit found it at
p02216-02289.txt:3191. Preserve original PDFs and K09 (171 docs, 10693 vectors).
Probe does not implement a PDF parser or indexer.
"""
from pathlib import Path
import hashlib
import importlib.metadata
import json
import re
import time
import sys
import pymupdf

LIB = Path("/opt/haystack/library")
OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=False)
assert importlib.metadata.version("pymupdf") == "2.2"
print("PYMUPDF", importlib.metadata.version("pymupdf"), flush=True)
cases = [
    ("error", "oracle-db_19c_error-messages_E95938-07.pdf", 2203, 2205,
     ["ORA-01552"], ["Cause", "Action", "rollback_segments", "undo tablespace"]),
    ("rollstat", "oracle-db_19c_reference_E96196-45.pdf", 2113, 2116,
     ["V$ROLLSTAT"], ["USN", "RSSIZE", "WRITES", "STATUS", "CON_ID"]),
    ("mvcc", "postgresql_18.7_documentation.pdf", 550, 554,
     ["Multiversion Concurrency Control", "Transaction Isolation"],
     ["snapshot", "dirty read", "Read Committed"]),
]
manuals = {c[1] for c in cases} | {"oracle-db_19c_administrators-guide_E96348-21.pdf"}
for name in sorted(manuals):
    src = LIB / name
    with pymupdf.open(src) as doc:
        toc = doc.get_toc()
        print("PDF", json.dumps({"file":name,"pages":len(doc),
            "bytes":src.stat().st_size,"bookmarks":len(toc),
            "sha256":hashlib.sha256(src.read_bytes()).hexdigest()},ensure_ascii=False),flush=True)
        for level,title,page in toc:
            if re.search(r"V\$UNDOSTAT|V\$ROLLSTAT|V\$PARAMETER|DBA_ROLLBACK_SEGS|ORA-01552|Multiversion Concurrency Control|Transaction Isolation",title,re.I):
                print("BOOKMARK",level,page,title,flush=True)
        (OUT/(src.stem+".toc.json")).write_text(json.dumps(toc,ensure_ascii=False,indent=2))
# Locate the actual definition page using a read-only scan of the known
# source range; this is evaluation ground truth, not a parser strategy.
ref = LIB / "oracle-db_19c_reference_E96196-45.pdf"
with pymupdf.open(ref) as doc:
    rx = re.compile(r"(?m)^\s*9\.126\s+V\$UNDOSTAT\s*$")
    pages = [i for i in range(2216,min(2289,len(doc))) if rx.search(doc[i].get_text())]
    print("UNDOSTAT HEADING PAGES (zero-based)",pages,flush=True)
    if len(pages)==1:
        cases.append(("undostat",ref.name,max(0,pages[0]-1),min(len(doc)-1,pages[0]+3),
                      ["V$UNDOSTAT"],["BEGIN_TIME","END_TIME","UNDOBLKS","MAXCONCURRENCY","TUNED_UNDORETENTION"]))
    else:
        print("UNDOSTAT probe skipped: heading not uniquely located by literal check",flush=True)

for label,name,first,last,anchors,terms in cases:
    print("\n===== CASE",label,"PDF INDEX",first,last,"=====",flush=True)
    with pymupdf.open(LIB/name) as original, pymupdf.open() as sample:
        assert 0<=first<=last<len(original)
        # Native PDF page selection into memory, original never saved/changed.
        sample.insert_pdf(original,from_page=first,to_page=last)
        t=time.monotonic()
        cd=sample.to_chunks(max_tokens=400,min_tokens=120,
                           table_mode="preserve",respect_section_starts=True,
                           header_footer_mode="exclude")
        print("SECONDS",round(time.monotonic()-t,3),flush=True)
        print("DIAGNOSTICS",json.dumps(cd.diagnostics,default=str),flush=True)
        sections=[]
        for s in cd.sections:
            row={"id":s.id,"title":s.title,"path":list(s.path),"level":s.level,
                 "pdf_index_start":first+s.page_start-1,
                 "pdf_index_end":first+s.page_end-1,
                 "text":s.text}
            sections.append(row)
            found=[x for x in anchors if x.casefold() in s.title.casefold()]
            print("SECTION",json.dumps({k:v for k,v in row.items() if k!="text"},ensure_ascii=False),
                  "chars",len(s.text),flush=True)
            if found:
                missing=[x for x in terms if x.casefold() not in s.text.casefold()]
                print("ANCHOR SECTION",found,"MISSING CHECK TERMS",missing,flush=True)
                print(s.text[:12000],flush=True)
        (OUT/(label+".sections.json")).write_text(json.dumps(sections,ensure_ascii=False,indent=2))
        (OUT/(label+".chunks.json")).write_text(json.dumps(cd.to_dicts(include_tagged=False),ensure_ascii=False,indent=2))
        (OUT/(label+".md")).write_text(cd.text)
        (OUT/(label+".source.txt")).write_text("\n".join(
            f"\n===== PDF PAGE INDEX {i} =====\n"+original[i].get_text()
            for i in range(first,last+1)))
        print("TABLES",len(cd.tables),"SECTIONS",len(sections),"CHUNKS",len(cd),flush=True)
        print("ANCHOR HEADINGS FOUND", [x for x in anchors if any(x.casefold() in s["title"].casefold() for s in sections)],flush=True)
        print("WHOLE SAMPLE MISSING CHECK TERMS",[x for x in terms if x.casefold() not in cd.text.casefold()],flush=True)
print("\nK15-B conversion probe finished; inspect complete output and source before judging quality.")
print("OUTPUT",OUT)
