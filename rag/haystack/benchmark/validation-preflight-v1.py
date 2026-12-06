#!/usr/bin/env python3
"""Read-only local PDF evidence preflight. No retrieval or embedding calls."""
import argparse, hashlib, json, re, subprocess
from pathlib import Path
from collections import defaultdict, Counter

def norm(s):
    return re.sub(r"\s+", " ", s).casefold()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--library",type=Path,default=Path("/opt/haystack/library"))
    p.add_argument("--output",type=Path,default=Path("/opt/haystack/benchmark/validation-v1-preflight.json"))
    args=p.parse_args()
    base=Path(__file__).parent/"datasets"
    cases=[]
    for group in ("logs","semantic","identifiers"):
        cases.extend(json.loads((base/f"validation-v1-{group}.json").read_text()))
    assert len(cases)==len({q["id"] for q in cases})==100
    groups=defaultdict(list)
    for q in cases: groups[q["product"],q["version"]].append(q)
    matches=defaultdict(list)
    anchor_counts=Counter()
    scanned=defaultdict(int)
    manifest=[]
    for path in sorted(args.library.glob("*.pdf")):
        fields=path.stem.split("_")
        key=tuple(fields[:2])
        if key not in groups: continue
        raw=subprocess.run(["pdftotext","-layout","-enc","UTF-8",str(path),"-"],check=True,stdout=subprocess.PIPE).stdout.decode("utf-8")
        pages=raw.split("\f")
        if pages[-1]=="": pages.pop()
        scanned[key]+=1
        manifest.append({"file":path.name,"sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"pages":len(pages)})
        normalized=[norm(t) for t in pages]
        for q in groups[key]:
            anchor=norm(q["anchor"])
            pattern=re.compile(r"(?<![\w$])"+re.escape(anchor)+r"(?![\w$])")
            terms=[norm(t) for t in q["terms"]]
            for i,page in enumerate(normalized):
                for m in pattern.finditer(page):
                    anchor_counts[q["id"]]+=1
                    if q["negative"]: continue
                    # Bounded forward excerpt, including next physical page.
                    # Candidate evidence only, not a certified section boundary.
                    tail=page[m.start():]+(" "+normalized[i+1] if i+1<len(pages) else "")
                    excerpt=tail[:2600]
                    if not all(t in excerpt for t in terms): continue
                    # Prefer compact evidence near the anchor.
                    end=max([len(anchor)]+[excerpt.index(t)+len(t) for t in terms])
                    proof=excerpt[:end]
                    if len(proof)<len(anchor): continue
                    matches[q["id"]].append({"file":path.name,"page":i+1,"next_page_possible":end>len(page)-m.start(),"span_chars":end,"excerpt":proof})
        print(f"SCANNED {path.name} | pages={len(pages)}",flush=True)
    results=[]
    for q in cases:
        candidates=sorted(matches[q["id"]],key=lambda x:(x["span_chars"],x["file"],x["page"]))
        n=anchor_counts[q["id"]]
        count=scanned[q["product"],q["version"]]
        if q["negative"]:
            status="ABSENT_IN_SCANNED_TEXT" if not n and count else "PRODUCT_VERSION_NOT_IN_LIBRARY" if not count else "NEGATIVE_CONFLICT"
        else:
            status="CANDIDATE_EVIDENCE" if candidates else "REVIEW_TERMS" if n else "REVIEW_ANCHOR"
        row={**q,"status":status,"anchor_occurrences":n,"files_scanned":count,"candidate_count":len(candidates),"candidates":candidates[:3]}
        results.append(row)
        top=candidates[0] if candidates else None
        print(f'{q["id"]} | {status} | anchors={n} | candidates={len(candidates)} | '+(f'{top["file"]} p{top["page"]} span={top["span_chars"]}' if top else q["anchor"]))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps({"manifest":manifest,"cases":results},ensure_ascii=False,indent=2)+"\n")
    print("SUMMARY:",dict(Counter(r["status"] for r in results)))
    print("OUTPUT:",args.output)
    print("PREFLIGHT COMPLETED — candidate excerpts require review before scoring")
if __name__=="__main__":
    main()
