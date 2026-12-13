#!/usr/bin/env python3
"""K18: isolated provisional native QMD lexical index, all K17 manuals.
Run inside CT251. Argument is transferred K17 directory, second is new pilot.
No GPU, embeddings, model download, source repair or Hermes changes.
"""
from pathlib import Path
from collections import Counter
import hashlib,json,os,re,sqlite3,subprocess,sys,time,shutil

LAB=Path("/opt/skynet-qmd-lab-v1")
NODE=LAB/"runtime/node-v24.24.0-linux-x64/bin/node"
PKG=LAB/"app/node_modules/@tobilu/qmd"
CLI=PKG/"dist/cli/qmd.js"
ORIGINAL=PKG/"dist/store.js"
OLD_SHA="fe52319fad22f35114facd1808253908dfcc69faf8343bc33e3ab7449aa2b824"
def sha(s): return hashlib.sha256(s.encode()).hexdigest()
def load(p): return json.loads(p.read_text(encoding="utf-8"))
def dump(p,v): p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding="utf-8")
def say(*a): print(*a,flush=True)
def bodyhash(s): return sha(s.strip())
def main():
    src,out=map(lambda s:Path(s).resolve(),sys.argv[1:])
    assert out.parent==LAB and out.name.startswith("k18-") and not out.exists()
    assert hashlib.sha256(ORIGINAL.read_bytes()).hexdigest()==OLD_SHA
    summary=load(src/"summary.json")
    progress=load(src/"progress.json")
    inventory=load(src/"inventory.json")
    assert summary["inventory_count"]==summary["converted"]==len(progress)==len(inventory)==44
    assert summary["failed"]==summary["duplicate_sources"]==0
    assert summary["records"]==118805 and summary["bundles"]==262
    assert len({r["sha256"] for r in inventory})==44
    assert {r["sha256"] for r in inventory}=={r["source_sha256"] for r in progress}
    assert shutil.disk_usage(LAB).free>10*1024**3,"need 10 GiB free for isolated pilot"
    out.mkdir()
    sources=out/"sources"; sources.mkdir()
    cfg=out/"config";cfg.mkdir()
    cache=out/"cache";cache.mkdir()
    results=out/"results";results.mkdir()
    # Tested K15-E processor protocol. Pass-through only, no parsing logic.
    adapter=out/"processor.mjs"
    adapter.write_text("""
let input = '';
for await (const chunk of process.stdin) input += chunk;
const request = JSON.parse(input);
if (request.version !== 1) throw Error('Unsupported request version');
const bundle = JSON.parse(Buffer.from(request.source.contentBase64, 'base64').toString('utf8'));
if (!Array.isArray(bundle.documents)) throw Error('Missing records');
process.stdout.write(JSON.stringify({version: 1, documents: bundle.documents}));
""")
    collections={}
    expected={}
    counts=Counter()
    staged=[]
    bundles=0
    for report in progress:
        assert report["status"].startswith("CONVERTED")
        folder=src/Path(report["output"]).name
        manifest=load(folder/"manifest.json")
        bykey={m["key"]:m for m in manifest}
        assert len(bykey)==len(manifest)==report["records"]
        source=report["source"]
        product,version=report["product"],report["version"]
        # Explicit filename tokens only; preserve genuinely unknown versions.
        m=re.match(r"solaris_(\d+(?:\.\d+)+)_",source,re.I)
        if m and product=="solaris" and version=="unknown":
            version=m.group(1)
        m=re.match(r"oracle-fmw_(\d+(?:\.\d+)+)_",source,re.I)
        if m and product=="oracle" and version=="unknown":
            product,version="oracle-fmw",m.group(1)
        col=re.sub(r"[^a-z0-9-]+","-",f"{product}-{version}".lower()).strip("-")
        directory=sources/col
        directory.mkdir(exist_ok=True)
        collections[col]={"path":str(directory),"pattern":"**/*.json",
                          "processor":{"command":[str(NODE),str(adapter)],
                                       "version":"k15e-records-v1","timeoutMs":10000}}
        seen=set()
        actual_bundles=sorted((folder/"bundles").glob("*.json"))
        assert len(actual_bundles)==report["bundles"]
        for bundle in actual_bundles:
            records=load(bundle)["documents"]
            assert 0<len(records)<=500
            for d in records:
                key=d["key"]; md=d["markdown"]
                assert key in bykey and key not in seen and key not in expected
                assert Path(key).name==key and key.endswith(".md")
                m=bykey[key]
                assert sha(md)==m["sha256"],key
                assert m["metadata"]["source"]==source
                assert m["metadata"]["product"]==report["product"]
                assert m["metadata"]["version"]==report["version"]
                assert md.startswith("---\nqmd:\n  metadata:\n")
                _,front,body=md.split("---\n",2)
                for k,v in (("product",product),("version",version)):
                    old="    "+k+": "+json.dumps(m["metadata"][k],ensure_ascii=False)
                    new="    "+k+": "+json.dumps(v,ensure_ascii=False)
                    assert front.splitlines().count(old)==1,(key,k)
                    front=front.replace(old+"\n",new+"\n",1)
                newmd="---\n"+front+"---\n"+body
                d["markdown"]=newmd
                expected[key]=(col,bodyhash(newmd))
                seen.add(key)
            dest=directory/bundle.name
            assert not dest.exists()
            raw=json.dumps({"documents":records},ensure_ascii=False).encode()
            assert len(raw)<8*1024*1024
            dest.write_bytes(raw)
            bundles+=1
        assert seen==set(bykey)
        counts[col]+=len(seen)
        staged.append(dict(source=source,source_sha256=report["source_sha256"],collection=col,
                           product=product,version=version,records=len(seen),
                           original_product=report["product"],original_version=report["version"],
                           conversion_issues=report["issues"]))
        say("STAGED",source,col,len(seen))
    assert len(expected)==summary["records"] and bundles==summary["bundles"]
    dump(out/"source-manifest.json",staged)
    dump(out/"expected-collections.json",dict(counts))
    config={"models":{"embed":"http://192.168.0.171:6381/v1#/opt/tei/models/bge-m3",
                      "embedOptions":{"revision":"tei-bge-m3-1.8.2"}},
            "collections":collections}
    dump(cfg/"index.yml",config)
    db=out/"index.sqlite"
    env=dict(os.environ)
    env.update(PATH=str(NODE.parent)+":/usr/local/bin:/usr/bin:/bin",
               QMD_CONFIG_DIR=str(cfg),XDG_CONFIG_HOME=str(out),
               XDG_CACHE_HOME=str(cache),INDEX_PATH=str(db),QMD_FORCE_CPU="1",
               NO_COLOR="1",PWD=str(out),CUDA_VISIBLE_DEVICES="")
    def qmd(*args):
        t=time.monotonic()
        subprocess.run([str(NODE),str(CLI),*args],cwd=out,env=env,check=True)
        return round(time.monotonic()-t,3)
    say("COLLECTIONS",json.dumps(counts,ensure_ascii=False))
    say("START NATIVE QMD UPDATE",len(expected),"records",bundles,"bundles")
    seconds=qmd("update")
    say("UPDATE_SECONDS",seconds)
    qmd("status")
    assert db.is_file()
    seen=set()
    got=Counter()
    mismatches=[]
    with sqlite3.connect(db.as_uri()+"?mode=ro",uri=True) as conn:
        for path,col,body in conn.execute("""SELECT d.path,d.collection,c.doc
                 FROM documents d JOIN content c ON c.hash=d.hash WHERE d.active=1"""):
            key=Path(path).name
            if key in seen or key not in expected or expected[key]!=(col,bodyhash(body)):
                mismatches.append(dict(key=key,collection=col))
            seen.add(key)
            got[col]+=1
        integrity=conn.execute("PRAGMA quick_check").fetchall()
    missing=sorted(set(expected)-seen)
    report=dict(status="PASS" if not mismatches and not missing and got==counts and integrity==[("ok",)] else "FAIL",
                expected_records=len(expected),indexed_records=sum(got.values()),expected_collections=dict(counts),
                actual_collections=dict(got),missing=missing,mismatches=mismatches,sqlite_quick_check=integrity,
                seconds=seconds,index_bytes=db.stat().st_size,output=str(out),embeddings_generated=False)
    dump(results/"summary.json",report)
    say("K18 SUMMARY",json.dumps({k:v for k,v in report.items() if k not in ("missing","mismatches")},ensure_ascii=False))
    say("MISSING",len(missing),"MISMATCHES",len(mismatches))
    assert report["status"]=="PASS","Index audit failed; inspect results/summary.json"
    say("K18 PASS; no embeddings. No original QMD changes.")
if __name__=="__main__":
    try: main()
    finally:
        assert hashlib.sha256(ORIGINAL.read_bytes()).hexdigest()==OLD_SHA
