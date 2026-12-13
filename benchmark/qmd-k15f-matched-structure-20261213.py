#!/usr/bin/env python3
"""K15-F: matched-content flat vs structured QMD pilot; native BGE-M3.
K15-E: 28/28, 77/77 identical body/title/hash, same rank order in 10
queries; 552/556 KiB, 1.732/2.002 s initial update. No vectors yet.
Run inside CT251. Keep K09 and K15-E unchanged; new isolated indexes.
This is a small matched Markdown grouping control, not a full K09 replay.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sqlite3
import subprocess as sp
import sys
import tempfile
import time
import urllib.request
import yaml

LAB=Path("/opt/skynet-qmd-lab-v1")
PKG=LAB/"app/node_modules/@tobilu/qmd"
NODE=LAB/"runtime/node-v24.24.0-linux-x64/bin/node"
ORIGINAL=PKG/"dist/store.js"
OLD="fe52319fad22f35114facd1808253908dfcc69faf8343bc33e3ab7449aa2b824"
NEW="3601654db4fb43b107b2989d384813cf5c84603fe29a4d6cf93836fb36e270d2"
PREV=LAB/"k15e-20261213-164639"
K09=LAB/"k09-four-manuals"

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    patchfile,out=(Path(x).resolve() for x in sys.argv[1:])
    assert out.parent==LAB and out.name.startswith("k15f-") and not out.exists()
    assert sha(ORIGINAL)==OLD
    base=yaml.safe_load((K09/"config/qmd/index.yml").read_text())
    models=base["models"]
    # Do not silently fall back to QMD's default local embedding model.
    assert models.get("embed")=="http://192.168.0.171:6381/v1#/opt/tei/models/bge-m3", "Unexpected embedding URI"
    assert models.get("embedOptions",{}).get("revision")=="tei-bge-m3-1.8.2", "Unexpected embedding revision"
    with urllib.request.urlopen("http://192.168.0.171:6381/info",timeout=10) as r:
        info=json.load(r)
    assert info["model_dtype"]=="float32" and info["model_id"]=="/opt/tei/models/bge-m3",info
    print("BGE-M3 remote TEI verified",flush=True)
    records=json.loads((PREV/"sources/records.json").read_text())["documents"]
    assert len(records)==77
    groups={}
    bodies={}
    for d in records:
        k=d["key"]
        group=next(x for x in ("error-dev","error-holdout-b","rollstat","undostat","mvcc") if k.startswith(x+"-"))
        assert d["markdown"].startswith("---\n")
        _,front,body=d["markdown"].split("---\n",2)
        meta=yaml.safe_load(front)["qmd"]["metadata"]
        groups.setdefault(group,[]).append((k,body,meta))
        bodies[k]=body
    assert len(groups)==5
    out.mkdir()
    flat=out/"flat-docs"
    flat.mkdir()
    for name,items in groups.items():
        meta=items[0][2].copy()
        assert all(m["source"]==meta["source"] and m["version"]==meta["version"] for _,_,m in items)
        meta["pdf_index_start"]=min(m["pdf_index_start"] for _,_,m in items)
        meta["pdf_index_end"]=max(m["pdf_index_end"] for _,_,m in items)
        meta["section"]="Matched sample "+name
        # Same body text in same source order, only document boundaries differ.
        # Frontmatter is represented once per block instead of once per section.
        body="\n\n".join(b.strip() for _,b,_ in items)+"\n"
        (flat/(name+".md")).write_text("---\n"+yaml.safe_dump({"qmd":{"metadata":meta}},allow_unicode=True,sort_keys=False)+"---\n\n"+body)
        print("MATCHED BLOCK",name,"sections",len(items),"chars",len(body),flush=True)
    oldenv=dict(os.environ)
    ns={"__name__":"k13h_import"}
    try:
        exec(compile(patchfile.read_text(),str(patchfile),"exec"),ns)
    finally:
        os.environ.clear()
        os.environ.update(oldenv)
    with tempfile.TemporaryDirectory(prefix=".qmd-k15f-",dir=PKG.parent) as tmp:
        cand=Path(tmp)
        shutil.copytree(PKG,cand,dirs_exist_ok=True,symlinks=True)
        store=cand/"dist/store.js"
        store.write_text(ns["patch"](store.read_text()))
        assert sha(store)==NEW
        sp.run([str(NODE),"--check",str(store)],check=True)
        cli=cand/"dist/cli/qmd.js"
        states={}
        def qmd(mode,*args,timeout=180):
            env=states[mode]["env"]
            t=time.monotonic()
            r=sp.run([str(NODE),str(cli),*args],cwd=out,env=env,text=True,capture_output=True,timeout=timeout)
            dt=round(time.monotonic()-t,4)
            if r.returncode:
                raise RuntimeError((mode,args,r.returncode,r.stdout,r.stderr))
            return r.stdout,dt
        for mode in ("flat","structured"):
            root=out/mode
            cfg=root/"config"
            cache=root/"cache"
            cfg.mkdir(parents=True)
            cache.mkdir()
            db=root/"index.sqlite"
            if mode=="flat":
                config={"collections":{"pilot":{"path":str(flat),"pattern":"**/*.md"}}}
            else:
                config=yaml.safe_load((PREV/"processor/config/index.yml").read_text())
                # Clone the previously verified index, including processor ledger.
                with sqlite3.connect((PREV/"processor/index.sqlite").as_uri()+"?mode=ro",uri=True) as src:
                    with sqlite3.connect(db) as dst:
                        src.backup(dst)
            config["models"]=models
            (cfg/"index.yml").write_text(json.dumps(config,indent=2))
            env=dict(oldenv)
            env.update(PATH=str(NODE.parent)+":/usr/local/bin:/usr/bin:/bin",
                       QMD_CONFIG_DIR=str(cfg),XDG_CONFIG_HOME=str(root),XDG_CACHE_HOME=str(cache),
                       INDEX_PATH=str(db),QMD_FORCE_CPU="1",NO_COLOR="1",PWD=str(out))
            states[mode]={"env":env,"db":db}
            print("\n===== "+mode.upper()+" =====",flush=True)
            if mode=="flat":
                print(qmd(mode,"update")[0],flush=True)
            status=qmd(mode,"status")[0]
            print(status,flush=True)
            assert re.search(r"Embedding:\s+configured remote",status), "Remote embedding not confirmed; stop before embed"
            effective=yaml.safe_load((cfg/"index.yml").read_text())["models"]
            assert effective==models and "192.168.0.171:6381" in str(effective.get("embed","")), "Embedding configuration drift"
            # Remote HTTP deadline is fixed at 30s; use native bounded document batches on CPU.
            print("EMBED BATCH: max-docs-per-batch=1 (both arms, CPU)",flush=True)
            text,seconds=qmd(mode,"embed","--max-docs-per-batch","1",timeout=900)
            print(text,"EMBED_SECONDS",seconds,flush=True)
            status=qmd(mode,"status")[0]
            print(status,flush=True)
            assert "Pending:" not in status and re.search(r"Vectors:\s+[1-9][\d,]* embedded",status), "Incomplete embeddings; stop before search"
            with sqlite3.connect(db.as_uri()+"?mode=ro",uri=True) as conn:
                count=conn.execute("SELECT count(*) FROM documents WHERE active=1").fetchone()[0]
            assert count==(5 if mode=="flat" else 77)
            print("INDEX_BYTES",db.stat().st_size,flush=True)
        cases=[
            ("E01","ORA-01552","error-dev",["error-dev-ORA-01552.md"],"Oracle error cause and action",
             "ORA-01552 cannot use system rollback segment for non-system tablespace"),
            ("E02","ORA-01078","error-holdout-b",["error-holdout-b-ORA-01078.md"],"Oracle error cause and action",
             "ORA-01078 failure in processing system parameters"),
            ("E03","V$ROLLSTAT","rollstat",["rollstat-3.md"],"Definition and columns of rollback segment statistics",
             "rollback segment statistics USN RSSIZE WRITES STATUS CON_ID"),
            ("E04","V$UNDOSTAT","undostat",["undostat-4.md"],"Definition and columns of undo statistics",
             "undo usage transaction concurrency MAXCONCURRENCY TUNED_UNDORETENTION"),
            ("E05","Transaction Isolation","mvcc",["mvcc-3.md","mvcc-6.md","mvcc-8.md"],"PostgreSQL transaction isolation semantics",
             "transaction isolation levels dirty reads read committed repeatable read"),
        ]
        rows=[]
        for case,term,group,expected,intent,vec in cases:
            for search,args in [
                ("lex",["search",'"'+term+'"']),
                ("hybrid",["query","intent: "+intent+"\nlex: "+'"'+term+'"'+"\nvec: "+vec,"--no-rerank"]),
                ("semantic",["query","intent: "+intent+"\nvec: "+vec,"--no-rerank"]),
            ]:
                for mode in states:
                    result,seconds=qmd(mode,*args,"-c","pilot","-n","5","--format","json")
                    hits=json.loads(result)
                    assert isinstance(hits,list)
                    names=[Path(h["file"]).name for h in hits]
                    want=[group+".md"] if mode=="flat" else expected
                    rank=next((i for i,n in enumerate(names,1) if n in want),None)
                    row=dict(case=case,term=term,search=search,mode=mode,rank=rank,
                             seconds=seconds,hits=[dict(file=n,line=h.get("line"),score=h.get("score")) for n,h in zip(names,hits)])
                    if rank is not None:
                        # Retrieve the entire relevant indexed unit as a size proxy,
                        # not a claim that the agent necessarily reads it all.
                        evidence,_=qmd(mode,"get",hits[rank-1]["docid"])
                        row["get_chars"]=len(evidence)
                        (out/(case+"-"+search+"-"+mode+".get.txt")).write_text(evidence)
                    rows.append(row)
                    print("RESULT",json.dumps(row,ensure_ascii=False),flush=True)
        (out/"results.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2))
        for mode in states:
            for search in ("lex","hybrid","semantic"):
                rr=[r for r in rows if r["mode"]==mode and r["search"]==search]
                print("SUMMARY",json.dumps(dict(mode=mode,search=search,
                      top1=sum(r["rank"]==1 for r in rr),top5=sum(r["rank"] is not None for r in rr),
                      total=len(rr),mean_seconds=round(sum(r["seconds"] for r in rr)/len(rr),4),
                      get_chars=sum(r.get("get_chars",0) for r in rr))),flush=True)
    print("OUTPUT",out,flush=True)
    print("K15-F completed. Rank is a document hit, not a full evidence/answer verdict.",flush=True)

if __name__=="__main__":
    try:
        main()
    finally:
        print("ORIGINAL QMD SHA256",sha(ORIGINAL),flush=True)
        assert sha(ORIGINAL)==OLD
