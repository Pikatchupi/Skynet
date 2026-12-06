#!/usr/bin/env python3
"""Dry run: normalize only locally corroborated PDF page occurrences, before splitting.
No embeddings, no index writes. Preserve original PDFs and report every edit.
"""
import hashlib, json, re, time
from pathlib import Path
from collections import Counter, defaultdict
from pypdf import PdfReader
from haystack import Document
from haystack.components.preprocessors import DocumentSplitter
from opensearchpy import OpenSearch, helpers

ROOT=Path("/opt/haystack")
BENCH=ROOT/"benchmark"
INDEX="skynet-hs-multi-v1"
def digest(s): return hashlib.sha256(s.encode("utf-8")).hexdigest()

def main():
    geo=json.loads((BENCH/"identifier-geometry-v1.json").read_text())
    audit=json.loads((BENCH/"identifier-verification-v1.json").read_text())
    manifest={r["file_name"]:r for r in json.loads((ROOT/"hs-multi-v1-manifest.json").read_text())}
    rules=defaultdict(lambda:defaultdict(Counter))
    for g in geo["geometry"]:
        if g["status"]!="GEOMETRY_SUPPORTED" or re.search(r"\d$",g["candidate"]): continue
        rules[g["file"]][g["page"]][(g["left"],g["right"])]+=1
    files=sorted({m["file"] for m in audit["matches"]})
    client=OpenSearch(hosts=["http://127.0.0.1:9200"])
    assert client.count(index=INDEX)["count"]==51810
    splitter=DocumentSplitter(split_by="word",split_length=300,split_overlap=50)
    report=[]
    for name in files:
        start=time.monotonic()
        path=ROOT/"library"/name
        row=manifest[name]
        assert hashlib.sha256(path.read_bytes()).hexdigest()==row["sha256"]
        old=[]; new=[]; edits=[]; skipped=[]
        reader=PdfReader(path)
        for i,page in enumerate(reader.pages,1):
            original=page.extract_text() or ""
            corrected=original
            old.append(original)
            for (left,right),expected in sorted(rules[name][i].items()):
                # Same physical page, exact two lines, following datatype.
                # Do not repair when the number of occurrences is ambiguous.
                pat=re.compile(r"(?m)^[ \t]*"+re.escape(left)+r"[ \t]*\r?\n[ \t]*"+re.escape(right)+r"[ \t]*\r?\n(?=[ \t]*(?:NUMBER|VARCHAR2?|CHAR|NCHAR|NVARCHAR2|RAW|DATE|TIMESTAMP|CLOB|BLOB|INTEGER|FLOAT|DECIMAL)\b)")
                found=list(pat.finditer(corrected))
                if len(found)!=expected:
                    skipped.append(dict(page=i,left=left,right=right,geometry_count=expected,text_count=len(found)))
                    continue
                corrected,n=pat.subn(left+right+"\n",corrected)
                edits.append(dict(page=i,left=left,right=right,replacement=left+right,count=n))
            new.append(corrected)
        old_doc=Document(content="\f".join(old),meta=dict(row))
        new_doc=Document(content="\f".join(new),meta=dict(row))
        old_chunks=splitter.run(documents=[old_doc])["documents"]
        new_chunks=splitter.run(documents=[new_doc])["documents"]
        indexed={h["_id"]:digest(h["_source"]["content"]) for h in helpers.scan(client,index=INDEX,query={"query":{"term":{"file_name":name}},"_source":["content"]})}
        rebuilt={d.id:digest(d.content) for d in old_chunks}
        identical=indexed==rebuilt
        report.append(dict(file=name,sha256=row["sha256"],old_chunks=len(old_chunks),indexed_chunks=len(indexed),new_chunks=len(new_chunks),original_reproduced=identical,old_text_sha256=digest(old_doc.content),new_text_sha256=digest(new_doc.content),edits=edits,skipped=skipped))
        print(f"{name} | old={len(old_chunks)} indexed={len(indexed)} reproduced={identical} new={len(new_chunks)} edits={sum(e['count'] for e in edits)} skipped={len(skipped)} | {time.monotonic()-start:.1f}s",flush=True)
    target=BENCH/"identifier-repair-plan-v1.json"
    target.write_text(json.dumps({"index":INDEX,"before_count":51810,"documents":report},ensure_ascii=False,indent=2)+"\n")
    print("Physical-page edits:",sum(e["count"] for r in report for e in r["edits"]))
    print("Skipped page/pairs:",sum(len(r["skipped"]) for r in report))
    print("All original chunks reproduced:",all(r["original_reproduced"] for r in report))
    print("Report:",target)
    print("DRY RUN COMPLETED — no index changes")
if __name__=="__main__": main()
