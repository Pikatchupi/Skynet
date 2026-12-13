#!/usr/bin/env python3
"""K16-D: recover native sections using PDF outline and clipped page ranges.
K16-C: all 5621 bundle hashes match; 16 of 17 missed owners contain the
identifier, often a heading misclassified as a table row. V$PARAMETER's
19 columns are present under 8.107; V$FS_FAILOVER_OBSERVERS not found in
its overlapping owner. PDF index 2436 contains only header/footer text
(0 images, 4 drawings); not a missing technical text page.
No full re-conversion, no source changes, no indexing. Candidates only.
"""
import hashlib
import json
from pathlib import Path
import re
import sys
import time
import pymupdf

root=Path(sys.argv[1])
src=Path("/opt/haystack/library/oracle-db_19c_reference_E96196-45.pdf")
out=Path(sys.argv[2])
assert not out.exists()
out.mkdir()
def load(p):
    return json.loads(p.read_text())
def dump(p,v):
    p.write_text(json.dumps(v,ensure_ascii=False,indent=2))
def say(*args):
    print(*args,flush=True)
summary=load(root/"summary.json")
assert hashlib.sha256(src.read_bytes()).hexdigest()==summary["source_sha256"]
missing=load(root/"heading-audit.json")["missing"]
assert len(missing)==17
rx=re.compile(r"^\s*(\d+\.\d+)\s+([A-Z][A-Z0-9_$#]*)\s*$")
def norm(s):
    return re.sub(r"\s+"," ",s.strip())
def bare(s):
    return re.sub(r"^\d+(?:\.\d+)*\s+","",norm(s))
def locate(doc,entry,name=None,section=None):
    idx=entry[2]-1
    assert 0<=idx<len(doc)
    page=doc[idx]
    assert page.rotation==0 and page.cropbox==page.rect, ("unexpected geometry",idx)
    # Verify the bookmark against an actual numbered heading in the page.
    lines=[norm(line) for line in page.get_text().splitlines()]
    matches=[line for line in lines if rx.fullmatch(line)
             and rx.fullmatch(line).group(2)==(name or bare(entry[1]))
             and (section is None or rx.fullmatch(line).group(1)==section)]
    assert len(set(matches))==1, ("ambiguous heading",idx,entry[1],matches)
    label=matches[0]
    hits=page.search_for(label)
    assert len(hits)==1, ("ambiguous geometry",idx,label,len(hits))
    return idx,hits[0],label

rows=[]
start=time.monotonic()
with pymupdf.open(src) as doc:
    toc=doc.get_toc()
    say("OUTLINE ENTRIES",len(toc))
    # Source text is an independent audit, not a bespoke indexer.
    # Oracle Reference column name lines precede a datatype line.
    type_rx=re.compile(r"^(?:NUMBER|VARCHAR2|NVARCHAR2|CHAR|NCHAR|DATE|TIMESTAMP|RAW|LONG|CLOB|BLOB|NCLOB|FLOAT|BINARY_FLOAT|BINARY_DOUBLE|INTERVAL|ROWID|UROWID|XMLTYPE)(?:\b|\()",re.I)
    for section,name in missing:
        row={"section":section,"name":name}
        rows.append(row)
        say("\n===== RECOVER",section,name,"=====")
        try:
            matches=[i for i,e in enumerate(toc) if bare(e[1])==name and e[2]>0
                and any(rx.fullmatch(norm(l)) and rx.fullmatch(norm(l)).groups()==(section,name)
                        for l in doc[e[2]-1].get_text().splitlines())]
            assert len(matches)==1, ("outline matches",matches)
            j=matches[0]
            nxt=next(e for e in toc[j+1:] if e[0]<=toc[j][0])
            first,a,title=locate(doc,toc[j],name,section)
            last,b,next_title=locate(doc,nxt)
            assert first<=last<=first+30
            assert first!=last or a.y0<b.y0
            say("BOUNDARIES",first,round(a.y0,2),title,"->",last,round(b.y0,2),next_title)
            source_parts=[]
            with pymupdf.open() as sample:
                for i in range(first,last+1):
                    p=doc[i]
                    assert p.rotation==0 and p.cropbox==p.rect
                    clip=pymupdf.Rect(p.rect)
                    if i==first: clip.y0=max(clip.y0,a.y0-.5)
                    if i==last: clip.y1=min(clip.y1,b.y0-.5)
                    if clip.height<1: continue
                    raw=p.get_text(clip=clip)
                    if not raw.strip(): continue
                    source_parts.append(raw)
                    # Use native PDF clipping; do not mutate source document.
                    sample.insert_pdf(doc,from_page=i,to_page=i)
                    q=sample[-1]
                    q.clip_to_rect(clip)
                    q.set_cropbox(clip)
                assert len(sample)>0
                raw="\n".join(source_parts)
                assert title in raw and next_title not in raw
                cd=sample.to_chunks(max_tokens=400,min_tokens=120,table_mode="preserve",
                                     respect_section_starts=True,header_footer_mode="exclude")
                md=cd.text
                assert md.strip()
                # Require the identifier in actual content, not synthetic metadata.
                exact=re.compile(r"(?<![A-Z0-9_$#])"+re.escape(name)+r"(?![A-Z0-9_$#])")
                assert exact.search(md), "identifier missing in conversion"
                raw_lines=[x.strip() for x in raw.splitlines() if x.strip()]
                expected=[x for x,y in zip(raw_lines,raw_lines[1:]) if re.fullmatch(r"[A-Z][A-Z0-9_$#]*",x) and type_rx.match(y)]
                # Detect cells even if datatype and name share a cell after conversion.
                actual=re.findall(r"(?m)^\|\s*\x60([A-Z][A-Z0-9_$#]*)\x60(?=\s*\||<br>)",md)
                missing_cols=[x for x in expected if x not in actual]
                row.update(first=first,last=last,expected_columns=expected,detected_columns=actual,
                           missing_columns=missing_cols,ordered_match=expected==actual,
                           chars=len(md),tables=len(cd.tables),diagnostics=cd.diagnostics)
                stem=section+"-"+name.replace("$","_")
                (out/(stem+".source.txt")).write_text(raw)
                (out/(stem+".md")).write_text(md)
                # Retain exact source text even if layout output needs further review.
                row["status"]="CANDIDATE" if expected and expected==actual else "REVIEW"
                say("RESULT",json.dumps(row,ensure_ascii=False,default=str))
                say("PREVIEW",md[:600].replace("\n"," | "))
        except Exception as e:
            row.update(status="REVIEW",error=repr(e))
            say("REVIEW",repr(e))
        dump(out/"audit.json",rows)
say("SUMMARY",json.dumps({"total":len(rows),"candidate":sum(r["status"]=="CANDIDATE" for r in rows),
                        "review":sum(r["status"]=="REVIEW" for r in rows),
                        "seconds":round(time.monotonic()-start,3)},ensure_ascii=False))
say("OUTPUT",out)
say("No original documents modified. No indexing. Candidates require source audit.")
