#!/usr/bin/env python3
"""Build a read-only repair proposal from PDF table geometry and audited candidates.
No network, embeddings or OpenSearch writes. Bounding boxes are evidence, not approval.
"""
import json,re,subprocess,xml.etree.ElementTree as ET
from pathlib import Path
from collections import defaultdict,Counter
ROOT=Path("/opt/haystack")
audit=json.loads((ROOT/"benchmark/identifier-verification-v1.json").read_text())
groups=defaultdict(set)
for m in audit["matches"]: groups[m["file"]].add((m["left"],m["right"]))
out=[]
for file,pairs in sorted(groups.items()):
    raw=subprocess.check_output(["pdftotext","-bbox-layout",str(ROOT/"library"/file),"-"])
    tree=ET.fromstring(raw)
    pages=tree.findall(".//{*}page")
    for number,page in enumerate(pages,1):
        words=[]
        for w in page.findall(".//{*}word"):
            words.append((w.text or "",*[float(w.attrib[k]) for k in ("xMin","yMin","xMax","yMax")]))
        bytext=defaultdict(list)
        for w in words: bytext[w[0]].append(w)
        for left,right in pairs:
            for l in bytext[left]:
                for r in bytext[right]:
                    h=l[4]-l[2]
                    if abs(l[1]-r[1])>3 or not 0.6*h<=r[2]-l[2]<=2.0*h: continue
                    if not .8<= (r[4]-r[2])/h <=1.2: continue
                    types=[w for w in words if re.fullmatch(r"(?:NUMBER|VARCHAR2?|CHAR|NCHAR|NVARCHAR2|RAW|DATE|TIMESTAMP|CLOB|BLOB|INTEGER|FLOAT|DECIMAL)(?:\([^)]*\))?",w[0]) and w[1]>max(l[3],r[3])+3 and abs(w[2]-l[2])<=h*2]
                    if not types: continue
                    # Digit suffix may be a footnote: never automatically approve.
                    candidate=left+right
                    status="REVIEW_DIGIT_SUFFIX" if re.search(r"\d$",candidate) else "GEOMETRY_SUPPORTED"
                    out.append(dict(file=file,page=number,left=left,right=right,candidate=candidate,status=status,left_box=l,right_box=r,datatype_boxes=types))
    print(file,"pages",len(pages),"geometry matches",sum(x["file"]==file for x in out),flush=True)
supported={(x["file"],x["left"],x["right"]) for x in out if x["status"]=="GEOMETRY_SUPPORTED"}
report={"geometry":out,"audit_occurrences":len(audit["matches"]),"supported_occurrences":sum((m["file"],m["left"],m["right"]) in supported for m in audit["matches"]),"supported_pairs":len(supported)}
path=ROOT/"benchmark/identifier-geometry-v1.json"
path.write_text(json.dumps(report,indent=2)+"\n")
print("Geometry statuses:",dict(Counter(x["status"] for x in out)))
print("Audit occurrences with same-file pair corroboration:",report["supported_occurrences"])
print("Supported file/pairs:",len(supported))
print("Known example:",[x for x in out if x["candidate"]=="ESTD_PGA_CACHE_HIT_PERCENTAGE"][:2])
print("Report:",path)
print("GEOMETRY CHECK COMPLETED — no index changes")
