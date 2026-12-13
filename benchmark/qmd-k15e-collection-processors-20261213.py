#!/usr/bin/env python3
"""K15-E: compare native Markdown and Collection Processors on identical data.

Run inside CT251. Only new isolated SQLite indexes; no embedding, no model
download, no changes to K09. Use the already validated K13-H candidate.
"""
import hashlib
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess as sp
import sys
import tempfile
import time

LAB = Path("/opt/skynet-qmd-lab-v1")
PKG = LAB / "app/node_modules/@tobilu/qmd"
NODE = LAB / "runtime/node-v24.24.0-linux-x64/bin/node"
ORIGINAL = PKG / "dist/store.js"
OLD_SHA = "fe52319fad22f35114facd1808253908dfcc69faf8343bc33e3ab7449aa2b824"
NEW_SHA = "3601654db4fb43b107b2989d384813cf5c84603fe29a4d6cf93836fb36e270d2"

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    bundle, patch_file, out = (Path(s).resolve() for s in sys.argv[1:])
    assert out.parent == LAB and out.name.startswith("k15e-")
    assert not out.exists() and sha(ORIGINAL) == OLD_SHA
    docs = json.loads(bundle.read_text())["documents"]
    keys = [d["key"] for d in docs]
    assert len(docs) == len(set(keys)) == 77
    assert all(Path(k).name == k and k.endswith(".md") for k in keys)
    assert all(set(d)=={"key","markdown"} and d["markdown"].startswith("---\nqmd:\n") for d in docs)
    assert bundle.stat().st_size <= 10*1024*1024
    out.mkdir()
    direct = out / "markdown"
    sources = out / "sources"
    direct.mkdir()
    sources.mkdir()
    shutil.copyfile(bundle, sources / "records.json")
    for d in docs:
        (direct / d["key"]).write_text(d["markdown"], encoding="utf-8")
    # Documented Collection Processor protocol; no parsing or retrieval logic.
    adapter = out / "processor.mjs"
    adapter.write_text("""
let input = '';
for await (const chunk of process.stdin) input += chunk;
const request = JSON.parse(input);
if (request.version !== 1) throw Error('Unsupported request version');
const bundle = JSON.parse(Buffer.from(request.source.contentBase64, 'base64').toString('utf8'));
if (!Array.isArray(bundle.documents)) throw Error('Missing records');
process.stdout.write(JSON.stringify({version: 1, documents: bundle.documents}));
""")
    # Import the already validated patch function, never run its benchmark.
    oldenv = dict(os.environ)
    ns = {"__name__":"k13h_import"}
    try:
        exec(compile(patch_file.read_text(), str(patch_file), "exec"), ns)
    finally:
        os.environ.clear()
        os.environ.update(oldenv)
    with tempfile.TemporaryDirectory(prefix=".qmd-k15e-",dir=PKG.parent) as tmp:
        candidate = Path(tmp)
        shutil.copytree(PKG,candidate,dirs_exist_ok=True,symlinks=True)
        store = candidate/"dist/store.js"
        store.write_text(ns["patch"](store.read_text()))
        assert sha(store)==NEW_SHA, sha(store)
        sp.run([str(NODE),"--check",str(store)],check=True)
        cli = candidate/"dist/cli/qmd.js"
        assert cli.exists()
        states={}
        def qmd(mode,*args):
            state=states[mode]
            env=state["env"]
            cmd=[str(NODE),str(cli),*args]
            t=time.monotonic()
            r=sp.run(cmd,cwd=out,env=env,text=True,capture_output=True,timeout=120)
            dt=round(time.monotonic()-t,4)
            if r.returncode:
                raise RuntimeError((mode,args,r.returncode,r.stdout,r.stderr))
            return r.stdout,dt
        def snapshot(mode):
            db=states[mode]["db"]
            assert db.is_file()
            with sqlite3.connect(db.as_uri()+"?mode=ro",uri=True) as conn:
                rows=conn.execute("""SELECT d.path,d.title,d.hash,c.doc
                    FROM documents d JOIN content c ON c.hash=d.hash
                    WHERE d.active=1 AND d.collection='pilot'""").fetchall()
            bykey={Path(path).name: (title,h,body) for path,title,h,body in rows}
            assert len(rows)==len(bykey)==77, (mode,len(rows))
            assert set(bykey)==set(keys)
            return bykey
        for mode,path,pattern in [
            ("direct",direct,"**/*.md"),
            ("processor",sources,"**/*.json")]:
            root=out/mode
            cfg=root/"config"
            cache=root/"cache"
            cfg.mkdir(parents=True)
            cache.mkdir()
            db=root/"index.sqlite"
            col={"path":str(path),"pattern":pattern}
            if mode=="processor":
                col["processor"]={"command":[str(NODE),str(adapter)],
                                  "version":"k15e-records-v1","timeoutMs":10000}
            # JSON is a valid YAML document. Global explicit config, no .qmd hooks.
            (cfg/"index.yml").write_text(json.dumps({"collections":{"pilot":col}},indent=2))
            env=dict(oldenv)
            env.update(PATH=str(NODE.parent)+":/usr/local/bin:/usr/bin:/bin",
                       QMD_CONFIG_DIR=str(cfg),XDG_CONFIG_HOME=str(root),
                       XDG_CACHE_HOME=str(cache),INDEX_PATH=str(db),
                       QMD_FORCE_CPU="1",NO_COLOR="1",PWD=str(out))
            states[mode]={"env":env,"db":db}
            print("\n===== INDEX",mode,"=====",flush=True)
            stdout,dt=qmd(mode,"update")
            print(stdout,"UPDATE_SECONDS",dt,flush=True)
            print(qmd(mode,"status")[0],flush=True)
            print(qmd(mode,"collection","metadata","pilot")[0],flush=True)
            before=snapshot(mode)
            stdout,dt=qmd(mode,"update")
            print(stdout,"UNCHANGED_UPDATE_SECONDS",dt,flush=True)
            after=snapshot(mode)
            assert before==after, mode+" changed on identical input"
            states[mode]["snapshot"]=after
            print("ACTIVE",len(after),"DB_BYTES",db.stat().st_size,flush=True)
        a,b=(states[m]["snapshot"] for m in ("direct","processor"))
        unequal=[k for k in keys if a[k]!=b[k]]
        print("CONTENT_TITLE_HASH_EQUAL",77-len(unequal),"/77",flush=True)
        print("CONTENT_TITLE_HASH_DIFFERENCES",unequal,flush=True)
        # Compare actual indexed body as well as equality between modes.
        # The store may intentionally normalize trailing whitespace.
        expected={d["key"]:d["markdown"] for d in docs}
        for mode in states:
            mismatch=[k for k in keys if states[mode]["snapshot"][k][2].strip()!=expected[k].strip()]
            print("SOURCE_BODY_MISMATCH",mode,mismatch,flush=True)
        cases=[
            ("ORA-01552","error-dev-ORA-01552.md"),
            ("ORA-01078","error-holdout-b-ORA-01078.md"),
            ("V$ROLLSTAT","rollstat-3.md"),
            ("V$UNDOSTAT","undostat-4.md"),
            ("Transaction Isolation","mvcc-3.md"),
        ]
        # For PostgreSQL use the actual section metadata, not an assumed ordinal.
        matches=[d["key"] for d in docs if '\n# 13.2. Transaction Isolation\n' in d["markdown"]]
        assert len(matches)==1, matches
        cases[-1]=(cases[-1][0],matches[0])
        def search(mode,query,metadata=None):
            args=["search",query,"-c","pilot","-n","5","--format","json"]
            if metadata is not None:
                args.extend(["--filter",json.dumps(metadata)])
            stdout,dt=qmd(mode,*args)
            hits=json.loads(stdout)
            assert isinstance(hits,list),hits
            return hits,dt
        def key(hit):
            return Path(hit["file"]).name
        comparisons=[]
        for term,wanted in cases:
            for query in (term,'"'+term+'"'):
                results={}
                for mode in states:
                    hits,dt=search(mode,query)
                    rank=next((i for i,h in enumerate(hits,1) if key(h)==wanted),None)
                    results[mode]=[key(h) for h in hits]
                    print("SEARCH",json.dumps(dict(mode=mode,query=query,wanted=wanted,
                        rank=rank,seconds=dt,hits=[dict(file=key(h),line=h.get("line"),score=h.get("score")) for h in hits]),ensure_ascii=False),flush=True)
                    comparisons.append(rank is not None)
                print("RANK_ORDER_EQUAL",query,results["direct"]==results["processor"],flush=True)
        for mode in states:
            for product,wanted in [("oracle",True),("postgresql",False)]:
                hits,dt=search(mode,"ORA-01552",{"field":"product","operator":"eq","value":product})
                ok=any(key(h)=="error-dev-ORA-01552.md" for h in hits) if wanted else not hits
                print("FILTER",mode,product,"hits",len(hits),"PASS" if ok else "FAIL",flush=True)
                comparisons.append(ok)
            hits,_=search(mode,"ORA-99999")
            print("NEGATIVE",mode,"hits",len(hits),flush=True)
            comparisons.append(not hits)
            hits,_=search(mode,'"ORA-01552"')
            expected_hit=next((h for h in hits if key(h)=="error-dev-ORA-01552.md"),None)
            if expected_hit:
                evidence,_=qmd(mode,"get",expected_hit["docid"])
                (out/(mode+"-ORA-01552.get.txt")).write_text(evidence)
                ok="ORA-01552" in evidence and "Cause:" in evidence and "Action:" in evidence
                print("GET",mode,"PASS" if ok else "FAIL",flush=True)
                comparisons.append(ok)
            else:
                comparisons.append(False)
        print("CHECKS",sum(comparisons),"/",len(comparisons),flush=True)
        print("OUTPUT",out,flush=True)
        if unequal or not all(comparisons):
            raise SystemExit("K15-E: differences require review; no promotion")
    print("K15-E PASS: isolated lexical indexes retained; temporary patched executable removed.",flush=True)

if __name__=="__main__":
    try:
        main()
    finally:
        print("ORIGINAL QMD SHA256",sha(ORIGINAL),flush=True)
        assert sha(ORIGINAL)==OLD_SHA
