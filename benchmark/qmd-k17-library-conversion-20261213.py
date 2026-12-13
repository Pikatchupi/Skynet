#!/usr/bin/env python3
"""K17 - provisional full-library conversion, CPU only.
Do not repair PDF exceptions in this phase. Keep independent source hashes,
native canonical Markdown, QMD processor bundles and review manifests.
One subprocess per PDF releases native parser memory between manuals.
No QMD, TEI, GPU service or Hermes configuration changes.
"""
from pathlib import Path
from collections import Counter
from itertools import groupby
import hashlib
import importlib.metadata
import json
import os
import re
import subprocess
import sys
import time
import traceback

LIB=Path("/opt/haystack/library")
LAB=Path("/opt/haystack/experiments/qmd-structure")
REV="k17-native-layout-v1"
def dump(p,v):
    tmp=p.with_suffix(p.suffix+".tmp")
    tmp.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding="utf-8")
    tmp.replace(p)
def load(p): return json.loads(p.read_text(encoding="utf-8"))
def say(*a): print(*a,flush=True)
def digest(p):
    h=hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""): h.update(b)
    return h.hexdigest()
def identity(p):
    # Only explicit product/version tokens in filenames; never infer a
    # version from copyright dates or the newest installed product.
    s=p.stem.lower()
    m=re.match(r"oracle[-_]db[-_](\d+[cig]|\d+(?:\.\d+)+)(?:[-_]|$)",s)
    if m: return "oracle",m.group(1)
    m=re.match(r"postgresql[-_](\d+(?:\.\d+)*)(?:[-_]|$)",s)
    if m: return "postgresql",m.group(1)
    if "oracle" in s: return "oracle","unknown"
    if "postgresql" in s: return "postgresql","unknown"
    if "solaris" in s: return "solaris","unknown"
    if "redhat" in s or "red_hat" in s or "rhel" in s: return "redhat","unknown"
    if re.search(r"(^|[-_])sap([-_]|$)",s): return "sap","unknown"
    if "proxmox" in s: return "proxmox","unknown"
    if "zfs" in s: return "zfs","unknown"
    return "unknown","unknown"
def worker(src,out,sha,product,version):
    import pymupdf
    assert importlib.metadata.version("pymupdf")=="2.2"
    assert digest(src)==sha
    out.mkdir(exist_ok=False)
    bundles=out/"bundles"; bundles.mkdir()
    t=time.monotonic()
    rx=re.compile(r"^\s*(\d+\.\d+)\s+([A-Z][A-Z0-9_$#]*)\s*$")
    err_rx=re.compile(r"(?m)^\s*(ORA-\d{5})\s*:")
    with pymupdf.open(src) as doc:
        pages=len(doc)
        expected=set()
        errors=set()
        for p in doc:
            s=p.get_text()
            expected.update(m.groups() for l in s.splitlines() if (m:=rx.fullmatch(l)))
            if product=="oracle" and "error" in src.name.lower():
                errors.update(err_rx.findall(s))
        cd=doc.to_chunks(max_tokens=400,min_tokens=120,table_mode="preserve",
                         respect_section_starts=True,header_footer_mode="exclude")
        chunks=cd.to_dicts(include_tagged=False)
        canonical=cd.text
        (out/"canonical.md").write_text(canonical,encoding="utf-8")
        dump(out/"diagnostics.json",cd.diagnostics)
        issues=[]
        if "\n\n".join(c["text"] for c in chunks).strip()!=canonical.strip():
            issues.append("native chunk reconstruction mismatch; canonical retained")
        if not chunks or not canonical.strip(): raise RuntimeError("empty native conversion")
        covered=set()
        found=set()
        seen=Counter()
        records=[]
        manifest=[]
        for owner,items in groupby(chunks,key=lambda c:c["metadata"]["section_id"]):
            group=list(items)
            path=group[0]["metadata"]["section_path"] or []
            if not all((c["metadata"]["section_path"] or [])==path for c in group):
                issues.append("inconsistent native section path")
            body="\n\n".join(c["text"] for c in group)
            first=min(c["metadata"]["page_start"] for c in group)-1
            last=max(c["metadata"]["page_end"] for c in group)-1
            assert 0<=first<=last<pages
            for c in group:
                covered.update(range(c["metadata"]["page_start"]-1,c["metadata"]["page_end"]))
            title=path[-1] if path else "Continuation of "+src.name
            if (m:=rx.fullmatch(title)): found.add(m.groups())
            stable=hashlib.sha256(json.dumps([sha,path,first],ensure_ascii=False).encode()).hexdigest()[:20]
            seen[stable]+=1
            key=f"doc-{stable}-{seen[stable]}.md"
            meta=dict(source=src.name,product=product,version=version,pdf_index_start=first,
                      pdf_index_end=last,section=" > ".join(path))
            front="---\nqmd:\n  metadata:\n"+"".join("    "+k+": "+json.dumps(v,ensure_ascii=False)+"\n" for k,v in meta.items())+"---\n\n"
            md=front+"# "+title.replace("\n"," ")+"\n\n"+body.strip()+"\n"
            records.append(dict(key=key,markdown=md))
            manifest.append(dict(key=key,title=title,metadata=meta,chars=len(md),
                                 sha256=hashlib.sha256(md.encode()).hexdigest()))
        assert len({r["key"] for r in records})==len(records)
        # Native processor limits: below 10 MiB input, 1000 outputs,
        # 16 MiB output aggregate. Keep a conservative 8 MiB / 500 records.
        shard=[]; size=64; serial=0
        def flush():
            nonlocal size,serial
            if not shard: return
            serial+=1
            raw=json.dumps({"documents":shard},ensure_ascii=False).encode()
            assert len(raw)<8*1024*1024 and len(shard)<=500
            (bundles/f"{sha[:16]}-{serial:04d}.json").write_bytes(raw)
            shard.clear();size=64
        for r in records:
            n=len(json.dumps(r,ensure_ascii=False).encode())+2
            assert n<8*1024*1024-64,"oversized record: review before index"
            if len(shard)>=500 or size+n>=8*1024*1024: flush()
            shard.append(r);size+=n
        flush()
        missing=sorted(expected-found)
        # A missing heading is not proof of missing content.
        missing_pages=[dict(page=i,chars=len(doc[i].get_text().strip()))
                       for i in sorted(set(range(pages))-covered)]
        canonical_errors=set(re.findall(r"(?<![A-Z0-9-])ORA-\d{5}(?!\d)",canonical))
        missing_errors=sorted(errors-canonical_errors)
        if missing: issues.append(f"{len(missing)} unrecognized technical headings")
        if missing_pages: issues.append(f"{len(missing_pages)} pages outside chunk ranges")
        if missing_errors: issues.append(f"{len(missing_errors)} source error identifiers absent from canonical text")
        if "unknown" in (product,version): issues.append("product/version metadata needs review")
        if cd.diagnostics.get("figures_without_text"): issues.append("figures without text")
        if cd.diagnostics.get("degenerate_tables"): issues.append("degenerate tables")
        dump(out/"manifest.json",manifest)
        dump(out/"review.json",dict(issues=issues,missing_headings=missing,uncovered_pages=missing_pages,
                                   missing_error_identifiers=missing_errors))
        report=dict(source=src.name,source_sha256=sha,product=product,version=version,pages=pages,
                    records=len(records),bundles=serial,chunks=len(chunks),tables=len(cd.tables),
                    sections=len(cd.sections),canonical_chars=len(canonical),
                    audit_source_headings=len(expected),audit_missing_headings=len(missing),
                    pages_in_chunk_ranges=len(covered),issues=issues,seconds=round(time.monotonic()-t,3),
                    status="CONVERTED_WITH_REVIEW" if issues else "CONVERTED_UNVERIFIED",
                    adapter=REV)
        dump(out/"summary.json",report)
        say("DOCUMENT SUMMARY",json.dumps(report,ensure_ascii=False))
def main(out):
    assert out.parent==LAB and out.name.startswith("k17-library-")
    assert not out.exists()
    sources=sorted(p for p in LIB.rglob("*") if p.is_file() and p.suffix.lower()==".pdf")
    assert sources,"no PDF files found"
    out.mkdir()
    inventory=[]
    for src in sources:
        sha=digest(src)
        product,version=identity(src)
        inventory.append(dict(path=str(src),source=src.name,sha256=sha,product=product,version=version))
    dump(out/"inventory.json",inventory)
    say("INVENTORY",len(inventory),"PDF files (expected 44; actual count recorded)")
    for r in inventory: say(json.dumps(r,ensure_ascii=False))
    if len(inventory)!=44: say("REVIEW: actual PDF count differs from previous 44-manual checkpoint")
    totals=[];start=time.monotonic()
    used=set()
    for i,r in enumerate(inventory,1):
        # Unique per input, even when two files have identical contents.
        dest=out/f"{i:03d}-{r['sha256'][:16]}"
        log=out/f"{i:03d}.log"
        say("START",i,"/",len(inventory),r["source"],r["product"],r["version"])
        if r["sha256"] in used:
            totals.append(dict(**r,status="DUPLICATE_SOURCE_REVIEW"))
            dump(out/"progress.json",totals)
            continue
        used.add(r["sha256"])
        with log.open("w",encoding="utf-8") as f:
            rc=subprocess.run([sys.executable,__file__,"--worker",r["path"],str(dest),r["sha256"],r["product"],r["version"]],
                              stdout=f,stderr=subprocess.STDOUT).returncode
        if rc==0 and (dest/"summary.json").is_file():
            report=load(dest/"summary.json")
            report.update(path=r["path"],output=str(dest),log=str(log))
        else:
            report=dict(**r,status="FAILED",returncode=rc,output=str(dest),log=str(log))
            say("FAILED LOG TAIL",log.read_text(errors="replace")[-2000:])
        totals.append(report)
        dump(out/"progress.json",totals)
        say("FINISH",i,"/",len(inventory),json.dumps(report,ensure_ascii=False))
    good=[r for r in totals if r["status"].startswith("CONVERTED")]
    result=dict(inventory_count=len(inventory),converted=len(good),
                failed=sum(r["status"]=="FAILED" for r in totals),
                duplicate_sources=sum(r["status"]=="DUPLICATE_SOURCE_REVIEW" for r in totals),
                pages=sum(r["pages"] for r in good),records=sum(r["records"] for r in good),
                bundles=sum(r["bundles"] for r in good),review=sum(bool(r["issues"]) for r in good),
                seconds=round(time.monotonic()-start,3),output=str(out),status="PROVISIONAL_NOT_VALIDATED")
    dump(out/"summary.json",result)
    say("LIBRARY SUMMARY",json.dumps(result,ensure_ascii=False))
    say("OUTPUT",out)
    say("No index or GPU changes. Conversion defects deferred to post-RAG validation.")
if __name__=="__main__":
    if len(sys.argv)>1 and sys.argv[1]=="--worker":
        worker(Path(sys.argv[2]),Path(sys.argv[3]),*sys.argv[4:7])
    else:
        main(Path(sys.argv[1]).resolve())
