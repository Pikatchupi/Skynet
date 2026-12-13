#!/usr/bin/env python3
"""K15-D: native header callback and section-owner export, bounded sample.
No new packages, no QMD update or index changes. Prepare candidate records
for subsequent direct Markdown vs Collection Processor comparison.
"""
from pathlib import Path
import collections
import hashlib
import json
import re
import sys
import pymupdf
import pymupdf4llm

BASE=Path("/opt/haystack/experiments/qmd-structure")
PREV=BASE/"results-20261213-150327"
LIB=Path("/opt/haystack/library")
OUT=Path(sys.argv[1])
OUT.mkdir(parents=True,exist_ok=False)
MD=OUT/"markdown"
MD.mkdir()
records=[]
def emit(key,title,body,source,product,version,first,last,path):
    assert body.strip() and 0<=first<=last
    meta=dict(source=source,product=product,version=version,
              pdf_index_start=first,pdf_index_end=last,section=" > ".join(path))
    # JSON strings are valid YAML scalar strings; metadata is QMD's native frontmatter.
    front="---\nqmd:\n  metadata:\n"+ "".join(
        "    "+k+": "+json.dumps(v,ensure_ascii=False)+"\n" for k,v in meta.items())+"---\n\n"
    text=front+"# "+title.replace("\n"," ")+"\n\n"+body.strip()+"\n"
    record=dict(key=key+".md",markdown=text)
    assert not (MD/record["key"]).exists(),key
    (MD/record["key"]).write_text(text)
    records.append(record)
    print("RECORD",key,"pages",first,last,"chars",len(text),flush=True)

# The existing native chunks have one innermost owner. Aggregate adjacent
# chunks with identical ownership; retain unowned content and parent intro.
for label,source,offset,product,version in [
    ("rollstat","oracle-db_19c_reference_E96196-45.pdf",2113,"oracle","19c"),
    ("undostat","oracle-db_19c_reference_E96196-45.pdf",2276,"oracle","19c"),
    ("mvcc","postgresql_18.7_documentation.pdf",550,"postgresql","18.7"),
]:
    chunks=json.loads((PREV/(label+".chunks.json")).read_text())
    canonical=(PREV/(label+".md")).read_text()
    joined="\n\n".join(c["text"] for c in chunks)
    assert joined.strip()==canonical.strip(),("chunk reconstruction mismatch",label)
    # groupby preserves reading order, including a return to a parent.
    total=0
    for i,(owner,items) in enumerate(__import__("itertools").groupby(
            chunks,key=lambda c:c["metadata"]["section_id"])):
        group=list(items)
        path=group[0]["metadata"]["section_path"]
        assert all(c["metadata"]["section_path"]==path for c in group)
        body="\n\n".join(c["text"] for c in group)
        first=offset+min(c["metadata"]["page_start"] for c in group)-1
        last=offset+max(c["metadata"]["page_end"] for c in group)-1
        title=path[-1] if path else "Continuation of "+source
        total+=len(body)
        emit(label+"-"+str(i),title,body,source,product,version,first,last,path)
    print("OWNERSHIP",label,"chunks",len(chunks),"canonical_chars",len(canonical),
          "group_body_chars",total,flush=True)

# The legacy converter exposes the documented hdr_info callback. Recognize
# a bold technical error identifier at the start of a span, not references
# embedded in prose. This is a document-family header rule, not a PDF parser.
rx=re.compile(r"^[A-Z][A-Z0-9]{1,15}-\d{3,8}\s*:")
def error_header(span,page=None):
    if (span.get("flags",0)&16) and rx.match(span["text"].strip()):
        return "# "
    return ""

# Source identifier extraction is an audit oracle, separate from conversion.
src_rx=re.compile(r"(?m)^\s*([A-Z][A-Z0-9]{1,15}-\d{3,8})\s*:")
md_rx=re.compile(r"(?m)^#\s+[*_\x60 ]*([A-Z][A-Z0-9]{1,15}-\d{3,8})\s*:")
pymupdf4llm.use_layout(False)
source="oracle-db_19c_error-messages_E95938-07.pdf"
with pymupdf.open(LIB/source) as doc:
    for label,first,last in [("error-dev",2203,2205),("error-holdout-a",2206,2208),
                             ("error-holdout-b",2150,2152)]:
        pages=list(range(first,last+1))
        expected=src_rx.findall("\n".join(doc[i].get_text() for i in pages))
        md=pymupdf4llm.to_markdown(doc,pages=pages,hdr_info=error_header,
                                  page_chunks=False)
        (OUT/(label+".raw.md")).write_text(md)
        hits=list(md_rx.finditer(md))
        actual=[m.group(1) for m in hits]
        print("HEADER AUDIT",json.dumps(dict(case=label,expected=len(expected),
            actual=len(actual),missing=list((collections.Counter(expected)-collections.Counter(actual)).elements()),
            extra=list((collections.Counter(actual)-collections.Counter(expected)).elements()),
            ordered_match=expected==actual)),flush=True)
        if expected!=actual or not expected:
            print("NOT EXPORTED",label,"header audit failed",flush=True)
            continue
        # Export one record per identified Markdown heading. Page provenance
        # is deliberately the entire small source sample, not invented exact page.
        # Check each entry has its own Cause/Action before exporting.
        for i,m in enumerate(hits):
            end=hits[i+1].start() if i+1<len(hits) else len(md)
            body=md[m.start():end].strip()
            if "Cause:" not in body or "Action:" not in body:
                print("NOT EXPORTED",m.group(1),"incomplete entry",flush=True)
                continue
            emit(label+"-"+m.group(1),m.group(1),body,source,"oracle","19c",
                 first,last,[m.group(1)])
        # Text before the first heading remains available in raw.md; never
        # promote this partial sample as a complete manual conversion.
pymupdf4llm.use_layout(True)
bundle=OUT/"processor-input.json"
bundle.write_text(json.dumps({"documents":records},ensure_ascii=False))
print("CANDIDATE DOCUMENTS",len(records),"bundle_bytes",bundle.stat().st_size,flush=True)
print("OUTPUT",OUT,flush=True)
print("No index created; inspect samples, row coverage and page boundaries before promotion.")
