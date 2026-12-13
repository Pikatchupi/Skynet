#!/usr/bin/env python3
"""K16-E: native table extraction on original pages, only 17 exceptions.
K16-D actual: 0/17 accepted; 14 outline-match failures, 3 conversions
with questionable column audit and/or missing/truncated rows. No changes.
K16-E does not build an index, rewrite source text or promote candidates.
"""
from pathlib import Path
import hashlib
import inspect
import json
import re
import sys
import time
import pymupdf

root=Path(sys.argv[1])
out=Path(sys.argv[2])
assert not out.exists()
out.mkdir()
src=Path("/opt/haystack/library/oracle-db_19c_reference_E96196-45.pdf")
def load(p):
    return json.loads(p.read_text())
def dump(p,v):
    p.write_text(json.dumps(v,ensure_ascii=False,indent=2))
def say(*args):
    print(*args,flush=True)
assert hashlib.sha256(src.read_bytes()).hexdigest()==load(root/"summary.json")["source_sha256"]
missing=[tuple(x) for x in load(root/"heading-audit.json")["missing"]]
assert len(missing)==17
rx=re.compile(r"^\s*(\d+\.\d+)\s+([A-Z][A-Z0-9_$#]*)\s*$")
controls={
    "V$PARAMETER":"NUM NAME TYPE VALUE DISPLAY_VALUE DEFAULT_VALUE ISDEFAULT ISSES_MODIFIABLE ISSYS_MODIFIABLE ISPDB_MODIFIABLE ISINSTANCE_MODIFIABLE ISMODIFIED ISADJUSTED ISDEPRECATED ISBASIC DESCRIPTION UPDATE_COMMENT HASH CON_ID".split(),
    "DBA_STREAMS_TP_COMPONENT_STAT":"COMPONENT_ID COMPONENT_NAME COMPONENT_DB COMPONENT_TYPE SUB_COMPONENT_TYPE SESSION_ID SESSION_SERIAL# STATISTIC_TIME STATISTIC_NAME STATISTIC_VALUE STATISTIC_UNIT ADVISOR_RUN_ID ADVISOR_RUN_TIME".split(),
}
results=[]
start=time.monotonic()
with pymupdf.open(src) as doc:
    # Source heading locations already used in K16-B and K16-C.
    # Only use a next consecutive source heading for a section boundary.
    loc={}
    for i,p in enumerate(doc):
        for line in p.get_text().splitlines():
            m=rx.fullmatch(line)
            if m:
                loc.setdefault(m.group(1),[]).append((i,m.group(2)))
    toc=doc.get_toc()
    sig=inspect.signature(doc[0].find_tables)
    say("NATIVE FIND_TABLES SIGNATURE",str(sig))
    modes=[("default",{})]
    if "use_layout" in sig.parameters:
        modes.append(("without_layout",{"use_layout":False}))
    for sec,name in missing:
        row={"section":sec,"name":name}
        results.append(row)
        say("\n===== NATIVE TABLE AUDIT",sec,name,"=====")
        try:
            a=[p for p,n in loc[sec] if n==name]
            assert len(a)==1,("source heading ambiguity",a)
            chapter,num=map(int,sec.split("."))
            nxt=f"{chapter}.{num+1}"
            following=loc.get(nxt,[])
            assert len(following)==1,("next source heading ambiguity",nxt,following)
            first=a[0]
            last,nextname=following[0]
            assert first<=last<=first+30
            ah=doc[first].search_for(sec+" "+name)
            bh=doc[last].search_for(nxt+" "+nextname)
            assert len(ah)==len(bh)==1,("heading geometry",len(ah),len(bh))
            assert first<last or ah[0].y0<bh[0].y0
            say("BOUNDARIES",first,round(ah[0].y0,2),last,round(bh[0].y0,2),nxt,nextname)
            say("OUTLINE NEAR SOURCE",[(e[0],e[1],e[2]) for e in toc if first<=e[2]-1<=last][:20])
            row.update(first=first,last=last,modes={})
            raw=[]
            pages=[]
            for i in range(first,last+1):
                p=doc[i]
                clip=pymupdf.Rect(p.rect)
                if i==first: clip.y0=max(clip.y0,ah[0].y0-.5)
                if i==last: clip.y1=min(clip.y1,bh[0].y0-.5)
                if clip.height<1: continue
                text=p.get_text(clip=clip)
                raw.append(f"\n--- PDF index {i} ---\n"+text)
                pages.append((i,clip))
            raw_text="\n".join(raw)
            stem=sec+"-"+name.replace("$","_")
            (out/(stem+".source.txt")).write_text(raw_text)
            row["source_chars"]=len(raw_text)
            assert name in raw_text
            for mode,kwargs in modes:
                try:
                    tables=[]
                    columns=[]
                    for i,clip in pages:
                        # Keep the original page alive while extracting cells.
                        p=doc[i]
                        finder=p.find_tables(clip=clip,**kwargs)
                        for table in finder.tables:
                            cells=table.extract()
                            tables.append({"page":i,"bbox":list(table.bbox),"cells":cells,"markdown":table.to_markdown()})
                            for cells_row in cells:
                                if not cells_row or not isinstance(cells_row[0],str): continue
                                # Joining wrapped identifiers is an audit-only
                                # normalization, never applied to document text.
                                col=re.sub(r"\s+","",cells_row[0])
                                if re.fullmatch(r"[A-Z][A-Z0-9_$#]*",col):
                                    columns.append(col)
                    dump(out/(stem+"."+mode+".json"),tables)
                    (out/(stem+"."+mode+".md")).write_text("\n\n".join(f"PDF index {t['page']}\n\n"+t["markdown"] for t in tables))
                    check=controls.get(name)
                    result={"tables":len(tables),"columns":columns,
                            "control_expected":check,
                            "control_ordered_match":columns==check if check else None,
                            "control_missing":[c for c in check if c not in columns] if check else None}
                    row["modes"][mode]=result
                    say("MODE",mode,json.dumps(result,ensure_ascii=False))
                except Exception as e:
                    row["modes"][mode]={"error":repr(e)}
                    say("MODE ERROR",mode,repr(e))
            row["status"]="EXTRACTED_FOR_REVIEW"
            if name in ("V$PARAMETER","V$FS_FAILOVER_OBSERVERS","DBA_HIST_PERSISTENT_QMN_CACHE","DBA_STREAMS_TP_COMPONENT_STAT"):
                say("SOURCE TEXT",raw_text[:16000])
                for mode,_ in modes:
                    f=out/(stem+"."+mode+".md")
                    if f.exists(): say("NATIVE TABLES",mode,f.read_text()[:16000])
        except Exception as e:
            row.update(status="REVIEW",error=repr(e))
            say("REVIEW",repr(e))
        dump(out/"audit.json",results)
say("SUMMARY",json.dumps({"total":len(results),"bounded":sum(r["status"]=="EXTRACTED_FOR_REVIEW" for r in results),
                        "seconds":round(time.monotonic()-start,3)},ensure_ascii=False))
say("OUTPUT",out)
say("Extraction audit only. No documents promoted or indexed.")
