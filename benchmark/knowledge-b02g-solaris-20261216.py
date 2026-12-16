#!/usr/bin/env python3
"""B02-G: select historical defective pages, compare native Advanced to Poppler.
Read-only originals, isolated output. No automatic repair or publication.
"""
import hashlib,json,os,re,subprocess,time
from pathlib import Path
ROOT=Path("/opt/haystack")
BASE=ROOT/"experiments/qmd-structure/k24-converters"
ROLL=ROOT/"hs-solaris-repair-rollback.json"
CONFIG=BASE/"k25-batch-20261214-182102/mineru-config.yaml"
CLI=BASE/"mineru/bin/mineru-kit"
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def tokens(s): return re.findall(r"[^\W_]+(?:[-_][^\W_]+)*",s.lower())
def flat(s): return "".join(tokens(s))
old=json.loads(ROLL.read_text())["old_documents"]
groups={}
for hit in old:
    s=hit["_source"]
    groups.setdefault(s["file_name"],[]).append(s)
assert len(groups)==3
out=BASE/time.strftime("b02g-%Y%m%d-%H%M%S")
out.mkdir()
env=dict(os.environ,MINERU_CONFIG=str(CONFIG),MINERU_MODEL_ONNX_DEVICE="gpu",VK_DRIVER_FILES="/usr/share/vulkan/icd.d/nvidia_icd.json",PYTHONFAULTHANDLER="1")
report={"rollback_sha256":sha(ROLL),"config_sha256":sha(CONFIG),"cases":[]}
(out/"mineru-config.yaml").write_bytes(CONFIG.read_bytes())
def save(): (out/"results.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n")
print("OUT",out,flush=True)
for i,(name,records) in enumerate(sorted(groups.items()),1):
    pdf=ROOT/"library"/name
    digest=sha(pdf)
    assert all(r["sha256"]==digest for r in records)
    candidates=[]
    # Only use complete interior form-feed-delimited pages. Chunk start page
    # metadata may not describe every page in a chunk; verify against original.
    for r in records:
        parts=r["content"].split("\f")
        for j,body in enumerate(parts[1:-1],1):
            page=int(r["page_number"])+j
            if not 30<=page<=int(r["page_count"]): continue
            words=tokens(body)
            long=[w for w in words if len(w)>=45]
            if len(long)>=3:
                candidates.append((len(long),page,body))
    chosen=None
    for _,page,body in sorted(candidates,key=lambda x:(-x[0],x[1]))[:40]:
        ref=subprocess.check_output(["pdftotext","-f",str(page),"-l",str(page),"-layout",str(pdf),"-"],text=True)
        reference=flat(ref)
        # Match actual concatenated historical strings to the independent
        # original-page extraction. Require several independently matched lines.
        matches=[w for w in dict.fromkeys(tokens(body)) if len(w)>=45 and w in reference]
        if len(matches)<3: continue
        if len(tokens(ref))<150: continue
        chosen=(page,body,ref,matches[:5]);break
    if chosen is None:
        report["cases"].append({"file":name,"status":"NO_VERIFIED_PAGE"})
        save(); print(name,"NO_VERIFIED_PAGE",flush=True);continue
    page,body,ref,matches=chosen
    stem=f"{i:02d}"
    (out/f"{stem}.historical.txt").write_text(body)
    (out/f"{stem}.poppler.txt").write_text(ref)
    md=out/f"{stem}.md"
    cmd=[str(CLI),"parse",str(pdf),"--pages",str(page),"--tier","advanced","--format","markdown","--ocr-mode","txt","--output",str(md)]
    start=time.monotonic()
    with (out/f"{stem}.log").open("w") as log:
        proc=subprocess.run(cmd,env=env,stdout=log,stderr=subprocess.STDOUT)
    assert sha(pdf)==digest
    row={"file":name,"source_sha256":digest,"physical_page":page,"command":cmd,"rc":proc.returncode,"seconds":round(time.monotonic()-start,3),"historical_words":len(tokens(body)),"poppler_words":len(tokens(ref)),"historical_joined_examples":matches}
    if md.is_file():
        raw=md.read_text()
        # Diagnostic only: a concatenated historical token should not remain
        # as one token; match its letters in normalized output to detect loss.
        new=tokens(raw); newset=set(new); joined=flat(raw)
        row.update(output_sha256=sha(md),mineru_words=len(new),examples=[{"historical":w,"letters_present":w in joined,"still_joined":w in newset} for w in matches])
        row["status"]="SCREEN_OK" if proc.returncode==0 and all(x["letters_present"] and not x["still_joined"] for x in row["examples"]) else "REVIEW"
    else: row["status"]="ERROR"
    if proc.returncode: row["status"]="ERROR"
    report["cases"].append(row);save()
    print(json.dumps(row,ensure_ascii=False),flush=True)
print("FIN B02-G",out,flush=True)
