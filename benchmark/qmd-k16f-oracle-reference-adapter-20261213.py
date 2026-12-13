#!/usr/bin/env python3
"""Oracle Reference offline adapter v1, K16-F.
Inputs: K16-B immutable conversion and K16-E native table audit.
Outputs: corrected candidate section documents + original extracted evidence
+ explicit repair log. Never changes the original conversion or QMD.
Policy: expensive one-time per-edition preparation is acceptable; keep
native QMD/Hermes online. Reuse by PDF hash and adapter revision.
"""
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata

base, audit, out = map(Path,sys.argv[1:4])
assert not out.exists()
out.mkdir()
def load(p): return json.loads(p.read_text())
def dump(p,v): p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding="utf-8")
def sha(s): return hashlib.sha256(s.encode()).hexdigest()
summary=load(base/"summary.json")
source=summary["source"]
manifest=load(base/"manifest.json")
data=load(audit/"audit.json")
assert len(data)==17 and all(r["status"]=="EXTRACTED_FOR_REVIEW" for r in data)
ident=re.compile(r"[A-Z][A-Z0-9_$#]*")
datatype=re.compile(r"(?:NUMBER|VARCHAR2|NVARCHAR2|CHAR|NCHAR|DATE|TIMESTAMP|RAW|LONG|CLOB|BLOB|NCLOB|FLOAT|BINARY_FLOAT|BINARY_DOUBLE|INTERVAL|ROWID|UROWID|XMLTYPE)(?:\b|\()",re.I)
def clean(s):
    return str(s or "").replace("\u2060","").replace("\u200b","").strip()
def typ(s): return bool(datatype.match(clean(s)))
def normalize_space(s): return " ".join(clean(s).split())
def source_match(raw,parts,dt):
    # Require identifier fragments in order immediately before the native
    # datatype in the original extracted text, not a guessed concatenation.
    pattern=r"(?m)^[ \t]*"+r"[ \t]*\n[ \t]*".join(re.escape(p) for p in parts)
    pattern+=r"[ \t]*\n[ \t]*"+re.escape(normalize_space(dt).split()[0])
    pattern+=r"(?=[ \t\n(]|$)"
    # TIMESTAMP(3) etc may include trailing whitespace; compare first token.
    return list(re.finditer(pattern,raw))
def row_parts(row):
    # Native merged cell: identifier and datatype retained on separate lines.
    a=clean(row[0]) if row else ""
    b=clean(row[1]) if len(row)>1 else ""
    if ident.fullmatch(a) and typ(b): return a,b,False
    m=re.fullmatch(r"([A-Z][A-Z0-9_$#]*)\s+(.+)",a,re.S)
    if m and typ(m.group(2)): return m.group(1),m.group(2),True
    # Native wrapped identifier entirely inside one cell.
    lines=a.split()
    if len(lines)>1 and all(ident.fullmatch(x) for x in lines) and typ(b):
        return "".join(lines),b,False
    return None
def row_cells(c):
    return [clean(x) for x in (c or [])]
results=[]
documents=[]
for entry in data:
    name=entry["name"]
    sec=entry["section"]
    stem=sec+"-"+name.replace("$","_")
    raw=(audit/(stem+".source.txt")).read_text()
    tables=load(audit/(stem+".default.json"))
    row={"section":sec,"name":name,"pages":[entry["first"],entry["last"]],
         "source_text_sha256":sha(raw),"repairs":[],"issues":[],"columns":[]}
    evidence=[]
    cursor=-1
    for table in tables:
        rows=[row_cells(x) for x in table["cells"]]
        for j,c in enumerate(rows):
            p=row_parts(c)
            if p is None: continue
            col,dt,merged=p
            parts=clean(c[0]).split() if not merged else [col]
            if not all(ident.fullmatch(x) for x in parts):
                row["issues"].append({"row":c,"reason":"invalid identifier tokens"})
                continue
            # A native row may continue on the next row without a datatype.
            # Accept a join only if the original source proves that exact
            # sequence of fragments immediately precedes the datatype.
            matches=[]
            for n in range(0,min(4,len(rows)-j)):
                trial=parts[:]
                valid=True
                for extra in rows[j+1:j+n+1]:
                    frag=extra[0] if extra else ""
                    if not ident.fullmatch(frag) or (len(extra)>1 and extra[1]):
                        valid=False
                        break
                    trial.append(frag)
                if not valid: break
                for m in source_match(raw,trial,dt):
                    if m.start()>cursor:
                        matches.append((trial,m,n))
            if not matches:
                row["issues"].append({"row":c,"reason":"no ordered source name/datatype match"})
                continue
            # Unique earliest source occurrence. Distinct possible repairs
            # at that position are rejected, not resolved heuristically.
            pos=min(m.start() for _,m,_ in matches)
            best=[x for x in matches if x[1].start()==pos]
            signatures={("".join(parts),m.end(),n) for parts,m,n in best}
            if len(signatures)!=1:
                row["issues"].append({"row":c,"reason":"ambiguous repair"})
                continue
            parts,m,n=best[0]
            fixed="".join(parts)
            cursor=m.end()-1
            if fixed!=col or merged or len(parts)>1:
                row["repairs"].append({"native_name":c[0],"verified_name":fixed,
                    "source_fragments":parts,"datatype":normalize_space(dt),"pdf_index":table["page"],
                    "source_offset":m.start(),"merged_name_datatype":merged})
            row["columns"].append(fixed)
            evidence.append({"name":fixed,"datatype":normalize_space(dt),"pdf_index":table["page"],
                             "source_offset":m.start(),"native_cells":c,
                             "continuation_cells":rows[j+1:j+n+1]})
    controls=entry["modes"]["default"].get("control_expected")
    if controls and row["columns"]!=controls:
        row["issues"].append({"reason":"control column list mismatch","expected":controls})
    if not row["columns"]:
        row["issues"].append({"reason":"no verified columns"})
    if len(set(row["columns"]))!=len(row["columns"]):
        row["issues"].append({"reason":"duplicate column names"})
    # Every datatype anchor in the source is checked independently. This
    # intentionally conservative test can flag prose or wrapped types too.
    # An unaccounted anchor is a review item, not silently discarded.
    lines=list(re.finditer(r"(?m)^[ \t]*[A-Z][A-Z0-9_$#]*[ \t]*\n[ \t]*(?:NUMBER|VARCHAR2|NVARCHAR2|CHAR|NCHAR|DATE|TIMESTAMP|RAW|LONG|CLOB|BLOB|NCLOB|FLOAT|BINARY_FLOAT|BINARY_DOUBLE|INTERVAL|ROWID|UROWID|XMLTYPE)(?=\b|\()",raw))
    accounted=set()
    for e in evidence:
        start=e["source_offset"]
        # The last fragment can be the anchor for a wrapped identifier.
        for m in lines:
            if start<=m.start()<=start+len(e["name"])+20:
                accounted.add(m.start())
    unmatched=[{"offset":m.start(),"text":m.group()} for m in lines if m.start() not in accounted]
    if unmatched: row["issues"].append({"reason":"unaccounted source datatype anchors","anchors":unmatched})
    row["source_anchor_count"]=len(lines)
    row["source_anchor_accounted"]=len(accounted)
    row["status"]="CANDIDATE" if not row["issues"] else "REVIEW"
    row["scope_note"]="Verified name/datatype extraction only; full descriptions and prose retained verbatim below. No automatic promotion."
    meta={"source":source,"product":"oracle","version":"19c","pdf_index_start":entry["first"],
          "pdf_index_end":entry["last"],"section":sec+" "+name}
    front="---\nqmd:\n  metadata:\n"+"".join("    "+k+": "+json.dumps(v,ensure_ascii=False)+"\n" for k,v in meta.items())+"---\n\n"
    text=front+"# "+sec+" "+name+"\n\n## Verified column names and data types\n\n"
    text+="| Column | Datatype | PDF index |\n|---|---|---|\n"
    for e in evidence:
        text+="| "+e["name"]+" | "+e["datatype"].replace("|","\\|")+" | "+str(e["pdf_index"])+" |\n"
    text+="\n## Source text (original PDF extraction)\n\n"
    # Preserve all source prose, descriptions and examples rather than
    # silently trusting the layout converter's lossy table serialization.
    text+=raw
    key="reference-recovered-"+sec+"-"+name.replace("$","_")+".md"
    (out/key).write_text(text,encoding="utf-8")
    (out/(stem+".source.txt")).write_text(raw,encoding="utf-8")
    dump(out/(stem+".evidence.json"),evidence)
    row["key"]=key
    row["markdown_sha256"]=sha(text)
    row["overlapping_original_records"]=[r["key"] for r in manifest
        if r["metadata"]["pdf_index_start"]<=entry["last"] and r["metadata"]["pdf_index_end"]>=entry["first"]]
    results.append(row)
    if row["status"]=="CANDIDATE":
        documents.append({"key":key,"markdown":text})
    print(json.dumps(row,ensure_ascii=False),flush=True)
dump(out/"repair-manifest.json",results)
dump(out/"candidate-bundle.json",{"documents":documents})
print("SUMMARY",json.dumps({"total":len(results),"candidates":len(documents),
      "review":len(results)-len(documents),"repairs":sum(len(r["repairs"]) for r in results),
      "source_sha256":summary["source_sha256"]}),flush=True)
print("OUTPUT",out,flush=True)
print("No original documents modified. No indexing. Resolve overlaps before promotion.",flush=True)
