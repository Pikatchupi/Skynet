#!/usr/bin/env python3
"""K20-A: native full-library retrieval screening, no re-index, no model changes.
Run inside CT251. Compare bare/quoted lexical, typed hybrid and semantic queries.
Candidate rank is a provisional marker-based signal, not verified PDF fidelity.
Keep raw hits, complete get output and all top-five indexed passages for audit.
"""
import hashlib,json,os,re,sqlite3,subprocess,sys,time,urllib.request
from pathlib import Path
from collections import Counter

LAB=Path("/opt/skynet-qmd-lab-v1")
P=LAB/"k18-library-20261213-193035"
NODE=LAB/"runtime/node-v24.24.0-linux-x64/bin/node"
PKG=LAB/"app/node_modules/@tobilu/qmd"
CLI=PKG/"dist/cli/qmd.js"
STORE=PKG/"dist/store.js"
SHA="fe52319fad22f35114facd1808253908dfcc69faf8343bc33e3ab7449aa2b824"

# Deliberately include V$PARAMETER (known K16-C conversion problem).
# Expected markers refer to evidence within a record, not general answer correctness.
# exact source anchors and page provenance must still be audited.
ROLL="USN LATCH EXTENTS RSSIZE WRITES XACTS GETS WAITS OPTSIZE HWMSIZE SHRINKS WRAPS EXTENDS AVESHRINK AVEACTIVE STATUS CUREXT CURBLK CON_ID".split()
UNDO="BEGIN_TIME END_TIME UNDOTSN UNDOBLKS TXNCOUNT MAXQUERYLEN MAXQUERYID MAXCONCURRENCY UNXPSTEALCNT UNXPBLKRELCNT UNXPBLKREUCNT EXPSTEALCNT EXPBLKRELCNT EXPBLKREUCNT SSOLDERRCNT NOSPACEERRCNT ACTIVEBLKS UNEXPIREDBLKS EXPIREDBLKS TUNED_UNDORETENTION CON_ID".split()
# id, collection, lexical anchor, source filename substring (or empty),
# evidence markers, intent, semantic query, identifier/title check
CASES=[
 ("R01","oracle-19c","ORA-01552","error",["Cause","Action","rollback"],"Official error cause and action","ORA-01552 cannot use system rollback segment for non-system tablespace",True),
 ("R02","oracle-19c","ORA-01078","error",["Cause","Action","parameter"],"Official error cause and action","ORA-01078 failure in processing system parameters",True),
 ("R03","oracle-19c","V$ROLLSTAT","reference",ROLL,"Definition and all columns of V$ROLLSTAT","rollback segment statistics USN RSSIZE WRITES STATUS CON_ID",True),
 ("R04","oracle-19c","V$UNDOSTAT","reference",UNDO,"Definition and all columns of V$UNDOSTAT","undo usage transaction concurrency MAXCONCURRENCY TUNED_UNDORETENTION",True),
 ("R05","oracle-19c","V$PARAMETER","reference",["NAME","VALUE","DISPLAY_VALUE","ISDEFAULT","ISSYS_MODIFIABLE"],"Definition and columns of V$PARAMETER","initialization parameter current session value display value system modifiable",True),
 ("R06","oracle-19c","DBA_ROLLBACK_SEGS","reference",["SEGMENT_NAME","SEGMENT_ID","TABLESPACE_NAME","STATUS"],"Definition and columns of DBA_ROLLBACK_SEGS","rollback segment names tablespace status segment id",True),
 ("R07","oracle-19c","V$TRANSACTION","reference",["XIDUSN","XIDSLOT","XIDSQN","USED_UBLK","USED_UREC"],"Definition and columns of V$TRANSACTION","active transactions undo blocks records rollback segment transaction id",True),
 ("R08","postgresql-18-7","MVCC","",["MVCC","snapshot"],"Concurrency and visibility through multiversion concurrency control","readers and writers concurrent visibility transaction snapshots MVCC",False),
 ("R09","postgresql-18-7","Transaction Isolation","",["Read Committed","Repeatable Read"],"Documented transaction isolation behavior","read committed repeatable read two select statements snapshots concurrent updates",False),
 ("R10","postgresql-18-7","VACUUM FULL","",["VACUUM FULL","space"],"Space reclamation and locking differences between plain VACUUM and VACUUM FULL","vacuum full disk space operating system exclusive lock table rewrite plain vacuum",False),
 ("R11","postgresql-18-7","pg_stat_activity","",["datname","pid","state","query"],"Definition and columns of pg_stat_activity","pg_stat_activity current activity processes database state query columns",True),
 ("R12","postgresql-14-25","pg_stat_activity","",["datname","pid","state","query"],"Definition and columns of pg_stat_activity in PostgreSQL 14","pg_stat_activity current activity processes database state query columns",True),
 ("R13","solaris-11-3","non-global zone","",["non-global zone","ZFS"],"ZFS filesystems and non-global zones","ZFS file sharing dataset delegation in a non-global zone",False),
]

def dump(p,v): p.write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding="utf-8")
def load(p): return json.loads(p.read_text(encoding="utf-8"))
def say(*a): print(*a,flush=True)
def digest(): return hashlib.sha256(STORE.read_bytes()).hexdigest()
def split(doc):
    parts=doc.split("---\n",2)
    if len(parts)==3 and doc.startswith("---\n"):
        return parts[1],parts[2]
    return "",doc
def marker(text,word):
    # Technical identifiers require boundaries; natural language is literal.
    return bool(re.search(r"(?<![\w$#-])"+re.escape(word)+r"(?![\w$#-])",text,re.I))
def source_meta(front):
    m=re.search(r'(?m)^    source: (.*)$',front)
    if not m: return ""
    try: return json.loads(m.group(1))
    except ValueError: return m.group(1)
def evaluate(doc,case):
    _,col,term,source,markers,_,_,exact=case
    front,body=split(doc)
    src=source_meta(front)
    # Anchor/title signals are deliberately separate from evidence coverage.
    title=next((x for x in body.splitlines() if x.strip()),"")
    title_match=marker(title,term)
    term_match=marker(body,term)
    missing=[m for m in markers if not marker(body,m)]
    source_ok=not source or source.lower() in src.lower()
    return dict(source=src,title=title,source_ok=source_ok,anchor=term_match,
                title_match=title_match,missing_markers=missing,
                candidate=bool(source_ok and term_match and not missing))
def main():
    out=Path(sys.argv[1]).resolve()
    assert out.parent==LAB and out.name.startswith("k20a-") and not out.exists()
    assert digest()==SHA,"Unexpected original QMD build"
    k19=load(P/"results/k19-success.json")
    assert k19["status"]=="PASS" and k19["records"]==118805 and k19["cpu_restored"]
    assert k19["output"]==str(P)
    env=dict(os.environ)
    env.update(PATH=str(NODE.parent)+":/usr/local/bin:/usr/bin:/bin",
               QMD_CONFIG_DIR=str(P/"config"),XDG_CONFIG_HOME=str(P),
               XDG_CACHE_HOME=str(P/"cache"),INDEX_PATH=str(P/"index.sqlite"),
               QMD_FORCE_CPU="1",NO_COLOR="1",PWD=str(P),CUDA_VISIBLE_DEVICES="")
    out.mkdir()
    def qmd(label,*args,timeout=180):
        t=time.monotonic()
        try:
            r=subprocess.run([str(NODE),str(CLI),*args],cwd=P,env=env,
                             capture_output=True,text=True,timeout=timeout)
            rc,stdout,stderr=r.returncode,r.stdout,r.stderr
        except subprocess.TimeoutExpired as e:
            rc=124
            stdout=e.stdout or ""
            stderr=e.stderr or ""
            if isinstance(stdout,bytes): stdout=stdout.decode(errors="replace")
            if isinstance(stderr,bytes): stderr=stderr.decode(errors="replace")
        (out/(label+".stdout")).write_text(stdout,encoding="utf-8")
        (out/(label+".stderr")).write_text(stderr,encoding="utf-8")
        return rc,stdout,round(time.monotonic()-t,4)
    with urllib.request.urlopen("http://192.168.0.171:6381/info",timeout=10) as r:
        info=json.load(r)
    assert info["model_dtype"]=="float32" and info["model_id"]=="/opt/tei/models/bge-m3",info
    rc,status,_=qmd("status-before","status")
    assert rc==0 and "Pending:" not in status and re.search(r"Total:\s+118,?805 files indexed",status)
    assert "configured remote" in status
    dump(out/"preflight.json",dict(k19=k19,tei=info,qmd_sha=SHA))
    say("K19",json.dumps(k19))
    rows=[]
    with sqlite3.connect((P/"index.sqlite").as_uri()+"?mode=ro",uri=True,timeout=10) as db:
        db.execute("PRAGMA query_only=ON")
        counts=dict(db.execute("SELECT collection,count(*) FROM documents WHERE active=1 GROUP BY collection"))
        assert counts==load(P/"expected-collections.json")
        assert "postgresql-13" not in counts
        # Independently inspect converted records for evidence candidates before QMD search.
        # This is an offline audit of existing text, not an additional retrieval path for Hermes.
        bycol={}
        for case in CASES: bycol.setdefault(case[1],[]).append(case)
        candidates={}
        for col,cases in bycol.items():
            for case in cases: candidates[case[0]]=[]
            for path,doc in db.execute("""SELECT d.path,c.doc FROM documents d JOIN content c
                ON c.hash=d.hash WHERE d.active=1 AND d.collection=?""",(col,)):
                for case in cases:
                    if case[2].casefold() not in doc.casefold(): continue
                    e=evaluate(doc,case)
                    if e["candidate"]:
                        candidates[case[0]].append(dict(key=Path(path).name,**e))
        dump(out/"converted-candidates.json",candidates)
        for case in CASES:
            cid,col,term,source,markers,intent,vec,exact=case
            say("CASE",cid,col,term,"converted marker candidates",len(candidates[cid]))
            modes=[("lex",["search",term]),("quoted",["search",'"'+term+'"']),
                   ("hybrid",["query","intent: "+intent+"\nlex: "+term+"\nvec: "+vec,"--no-rerank"]),
                   ("semantic",["query","intent: "+intent+"\nvec: "+vec,"--no-rerank"])]
            for mode,args in modes:
                label=cid+"-"+mode
                rc,raw,secs=qmd(label,*args,"-c",col,"-n","5","--format","json")
                row=dict(case=cid,collection=col,term=term,mode=mode,seconds=secs,rc=rc,
                         converted_candidates=len(candidates[cid]),hits=[])
                try:
                    hits=json.loads(raw) if rc==0 else []
                    assert isinstance(hits,list)
                    for i,h in enumerate(hits,1):
                        key=Path(h["file"]).name
                        matches=db.execute("""SELECT d.path,c.doc FROM documents d JOIN content c
                             ON c.hash=d.hash WHERE d.active=1 AND d.collection=?
                             AND (d.path=? OR d.path LIKE ?)""",(col,key,"%/"+key)).fetchall()
                        if len(matches)!=1:
                            row["hits"].append(dict(rank=i,key=key,lookup_count=len(matches),hit=h))
                            continue
                        doc=matches[0][1]
                        (out/(label+"-"+str(i)+".indexed.md")).write_text(doc,encoding="utf-8")
                        row["hits"].append(dict(rank=i,key=key,score=h.get("score"),
                              line=h.get("line"),docid=h.get("docid"),**evaluate(doc,case)))
                    good=[h for h in row["hits"] if h.get("candidate")]
                    row["candidate_rank"]=good[0]["rank"] if good else None
                    if hits:
                        i=(row["candidate_rank"] or 1)-1
                        if hits[i].get("docid"):
                            grc,body,gs=qmd(label+"-get","get",hits[i]["docid"])
                            row.update(get_rc=grc,get_chars=len(body),get_seconds=gs)
                except (ValueError,AssertionError,KeyError,TypeError) as e:
                    row["parse_error"]=repr(e)
                rows.append(row)
                dump(out/"results.json",rows)
                say("RESULT",json.dumps({k:v for k,v in row.items() if k!="hits"},ensure_ascii=False))
        # Negative test: nonexistent error ID. Nonempty search results do not prove existence.
        rc,raw,secs=qmd("N01-ORA-99999","search","ORA-99999","-c","oracle-19c","-n","5","--format","json")
        n={"rc":rc,"seconds":secs,"postgresql_13_collection_present":False,
           "ora_99999_exact_marker_records":db.execute("""SELECT count(*) FROM documents d JOIN content c
           ON d.hash=c.hash WHERE d.active=1 AND d.collection='oracle-19c' AND instr(c.doc,'ORA-99999')>0""").fetchone()[0]}
        dump(out/"negative.json",n)
    summary={}
    for mode in ("lex","quoted","hybrid","semantic"):
        rr=[r for r in rows if r["mode"]==mode]
        summary[mode]=dict(total=len(rr),candidate_top1=sum(r.get("candidate_rank")==1 for r in rr),
             candidate_top5=sum(r.get("candidate_rank") is not None for r in rr),
             no_converted_candidate=sum(r["converted_candidates"]==0 for r in rr),
             errors=sum(bool(r["rc"] or r.get("parse_error") or r.get("get_rc",0)) for r in rr),
             mean_seconds=round(sum(r["seconds"] for r in rr)/len(rr),3))
    rc,after,_=qmd("status-after","status")
    assert rc==0 and "Pending:" not in after
    dump(out/"summary.json",dict(status="SCREENED_NOT_ACCEPTED",modes=summary,negative=n,output=str(out)))
    say("SUMMARY",json.dumps(summary))
    say("NEGATIVE",json.dumps(n))
    say("OUTPUT",out)
    say("Candidate ranks are marker signals only. Inspect source, section, snippets and get evidence before any acceptance.")
if __name__=="__main__":
    try: main()
    finally: assert digest()==SHA,"Original QMD changed"
