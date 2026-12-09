#!/usr/bin/env python3
"""AR27: compare the deployed baseline and candidate without modifying the checkout.

The retrieval comparison uses a single set of live MCP responses for both
variants. The SQL retry control reuses a known incompatible plan; it makes
one planning call, no answer generation and no SQL execution.
"""
import json
import subprocess
import sys
import hashlib
import tempfile
import traceback
from pathlib import Path

ROOT=Path("/opt/skynet-repo")
BASE="b90c0349106a250186e09c2170b16e90b47e6716"
CAND=sys.argv[1]
WRAPPER="rag/agent/skynet-agent-v2/pipeline_wrapper.py"
HELPER="rag/agent/benchmark/ar06-run.py"
DEPLOY=Path("/opt/haystack/pipelines/skynet-agent-v2/pipeline_wrapper.py")

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def load(ref, path):
    source=subprocess.check_output(["git","-C",str(ROOT),"show",ref+":"+path],text=True)
    ns={"__name__":"ar27_probe","__file__":str(ROOT/path)}
    exec(compile(source,str(ROOT/path),"exec"),ns)
    return ns

def goal(oid,query,product,version,anchors=(),sql=False,question=None):
    return {"id":oid,"query":query,"question":question or query,
            "product":"Oracle Database" if product=="oracle-db" else "PostgreSQL",
            "product_key":product,"version":version,"sql_requested":sql,
            "user_anchors":list(anchors),"hypothesis_anchors":[]}

def functional(candidate,wrapper):
    # Exercise the actual candidate in memory, using the existing baseline
    # dependencies and the candidate prepare function. No service changes.
    agent=object.__new__(wrapper["PipelineWrapper"])
    agent.setup()
    agent.a=candidate
    archive=Path(tempfile.mkdtemp(prefix="skynet-ar27-functional-"))
    print("TRACE:",archive,flush=True)
    prepare=candidate["prepare"]
    sequence=0
    def traced_prepare(plan,raw,**kwargs):
        nonlocal sequence
        sequence+=1
        result=prepare(plan,raw,**kwargs)
        status,windows,catalog=result
        (archive/f"retrieval-{sequence:02d}.json").write_text(json.dumps(
            {"plan":plan,"raw":raw,"status":status,"windows":windows,"catalog":catalog},
            ensure_ascii=False,indent=2),encoding="utf-8")
        print("EFFECTIVE PLAN:",json.dumps(plan,ensure_ascii=False),flush=True)
        print("RETRIEVAL STATUS:",json.dumps(status,ensure_ascii=False),flush=True)
        return result
    agent.a["prepare"]=traced_prepare

    def turn(label,history,question):
        print("\n========== "+label+" ==========",flush=True)
        history=history+[{"role":"user","content":question}]
        answer=[]
        for part in agent.stream_answer(history):
            answer.append(part)
            print(part,end="",flush=True)
        text="".join(answer)
        history=history+[{"role":"assistant","content":text}]
        (archive/(label+".json")).write_text(json.dumps(history,ensure_ascii=False,indent=2),encoding="utf-8")
        print("\n",flush=True)
        return history

    turn("ORA-600",[],"¿Cómo resuelvo un ORA-600?")
    pg=turn("PG-VACUUM",[],"En PostgreSQL 18.7, ¿qué diferencia hay entre VACUUM y VACUUM FULL? Explica sus implicaciones sobre el almacenamiento, los bloqueos y la disponibilidad del servicio. Consulta la documentación oficial local.")
    turn("PG-FOLLOWUP",pg,"¿Y cómo puedo comprobar si mis tablas necesitan VACUUM? Dame consultas SQL de solo lectura y explica cómo interpretar sus resultados.")
    turn("NEGATIVE",[],"En Oracle 19c, ¿cuál es la causa y acción oficial de ORA-99999? Consulta la documentación oficial local.")
    print("RESULTS:",archive,flush=True)
    print("Manual semantic review required. No SQL executed.",flush=True)

def main():
    before=[digest(ROOT/WRAPPER),digest(DEPLOY),digest(ROOT/HELPER)]
    assert before[0]==before[1],"Checkout/deployment mismatch"
    assert before[0]=="10a052030e15cb1b9b1d7a63eb227d6f23a12c6e441aa980e00ec415fb5854d5","Unexpected production baseline"
    try:
        baseline=load(BASE,HELPER)
        candidate=load(CAND,HELPER)
        wrapper=load(CAND,WRAPPER)
        if "--functional" in sys.argv[2:]:
            functional(candidate,wrapper)
            return
        select=wrapper["select_passages"]
        literal=baseline["R"]["literal"]

        if "--sql-only" not in sys.argv[2:]:
            print("========== 1. PROTECTION SCOPE ==========",flush=True)
            gs=[goal("T1","Oracle 19c ORA-00600","oracle-db","19c",["ORA-00600"]),
                goal("T2","Oracle 19c ORA-00600","oracle-db","19c",["ORA-00600"])]
            body="ORA-00600: synthetic fixture\nCause: fixture.\nAction: fixture."
            def fake(protected):
                e={"status":"retrieved","resolved_versions":{"oracle-db":["19c"]},
                    "sources":[{"label":"D1","id":"fixture","file":"fixture.pdf","product":"oracle-db",
                                "version":"19c","pages":[1],"protected":protected}],
                    "documentation":"[D1] Archivo: fixture.pdf; producto: oracle-db; versión: 19c\nPáginas físicas registradas de los fragmentos: 1\n"+body}
                return {"error":False,"result":{"isError":False,"content":[{"text":json.dumps(e)}]}}
            raw={"T1":fake(True),"T2":fake(False)}
            assert baseline["prepare"](gs,raw)==candidate["prepare"](gs,raw)
            st,ws,cat=candidate["prepare"](gs,raw,preserve_protected=True)
            assert ws["T1"]==ws["T2"]
            assert st["T1"]["protected_sources"]==["S1"]
            assert st["T2"]["protected_sources"]==[]
            print("PASS: default contract unchanged; protection isolated by goal")

            print("\n========== 2. SAME RETRIEVAL, DIFFERENT SELECTION ==========",flush=True)
            plan=[
                goal("A1","Oracle Database ORA-00600 error definition cause and action","oracle-db","",["ORA-00600"]),
                goal("A2","Oracle Database 19c ORA-00600 internal error cause action My Oracle Support","oracle-db","19c",["ORA-00600"]),
                goal("A3","Oracle 19c ORA-01552 official cause action clone database","oracle-db","19c",["ORA-01552"]),
                goal("A4","Oracle Database 19c ORA-99999","oracle-db","19c",["ORA-99999"]),
                goal("A5","difference between VACUUM and VACUUM FULL storage implications locks availability PostgreSQL 18.7","postgresql","18.7"),
                goal("A6","differences between VACUUM and VACUUM FULL storage management locking behavior service availability PostgreSQL 18.7 documentation","postgresql","18.7")
            ]
            raw,_=baseline["M"]["retrieve"](plan)
            bs,bw,bc=baseline["prepare"](plan,raw)
            cs,cw,cc=candidate["prepare"](plan,raw,preserve_protected=True)
            assert bw==cw and bc==cc,"Evidence changed before selection"
            for g in plan:
                oid=g["id"]
                print("\n",oid,g["query"],"\nSTATUS:",bs[oid],flush=True)
                print("PROTECTED:",cs[oid].get("protected_sources",[]))
                docs=[(sid,block.split("\n",3)[3]) for sid,block in bw.get(oid,[])]
                if not docs:
                    assert not cw.get(oid)
                    print("No evidence forwarded by either variant.")
                    continue
                old=select(docs,g["query"],[],[],literal)
                new=select(docs,g["query"],g["user_anchors"],cs[oid].get("protected_sources",[]),literal)
                if not g["user_anchors"]:
                    assert old==new
                    print("PASS: non-anchored selection unchanged on identical evidence")
                for label,rows in [("BASE",old),("AR27",new)]:
                    print(label)
                    for sid,passage in rows:
                        print("  SOURCE",sid,bc[sid]["pages"],"VERSION",bc[sid]["version"])
                        if g["user_anchors"]:
                            print(passage)
                        else:
                            print(passage[:400].replace("\n"," "))

        print("\n========== 3. SQL CONTRACT CONTROLS ==========",flush=True)
        repair=wrapper["repair_sql_plan"]
        original=goal("O01","PostgreSQL 18.7 query to retrieve dead tuples, live tuples, and last vacuum/analyze timestamps from pg_stat_all_tables and pg_class","postgresql","18.7",sql=True,question="¿Cómo identificar qué tablas en PostgreSQL 18.7 requieren VACUUM mediante estadísticas de mantenimiento y consultas de solo lectura?")
        good=goal("O02","PostgreSQL 18.7 routine vacuuming","postgresql","18.7")
        fixed=goal("O01","PostgreSQL 18.7 pg_stat_all_tables n_live_tup n_dead_tup last_vacuum","postgresql","18.7",sql=True,question="Muestra las estadísticas de filas estimadas y mantenimiento por tabla.")
        def unexpected(*a,**k):
            raise AssertionError("Unexpected planner call")
        def noop(*a,**k):
            pass
        def identity(p,_):
            return p
        assert repair([good],"","",unexpected,identity,noop)==[good]
        assert repair([original,good],"","",lambda *a,**k:[fixed],identity,noop)[1]==good
        assert repair([original,good],"","",lambda *a,**k:[original],identity,noop)==[original,good]
        assert repair([original,good],"","",lambda *a,**k:[],identity,noop)==[original,good]
        print("PASS: no retry for compatible plan, preserve valid goal, reject failed retry")
        user="En PostgreSQL 18.7, ¿qué diferencia hay entre VACUUM y VACUUM FULL?\n¿Y cómo puedo comprobar si mis tablas necesitan VACUUM? Dame consultas SQL de solo lectura y explica cómo interpretar sus resultados."
        archive=Path(tempfile.mkdtemp(prefix="skynet-ar27-sql-"))
        print("TRACE:",archive,flush=True)
        def save(name,value):
            (archive/name).write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding="utf-8")
            print("RETRY STAGE:",name,flush=True)
            if name=="response.json":
                print("RESPONSE STATUS:",value.get("status"),value.get("incomplete_details"),"USAGE:",value.get("usage"),flush=True)
            if name in ("metrics.json","structured-plan.json","budget.json"):
                print(json.dumps(value,ensure_ascii=False),flush=True)
        def traced_planner(*args,**kwargs):
            try:
                return baseline["P"]["make_plan"](*args,**kwargs)
            except Exception:
                failure=traceback.format_exc()
                (archive/"planner-error.txt").write_text(failure,encoding="utf-8")
                print(failure,flush=True)
                raise
        def traced_constrain(*args,**kwargs):
            try:
                result=baseline["constrain_plan"](*args,**kwargs)
                save("constrained-retry.json",result)
                return result
            except Exception:
                failure=traceback.format_exc()
                (archive/"scope-error.txt").write_text(failure,encoding="utf-8")
                print(failure,flush=True)
                raise
        effective=repair([original],user,user,traced_planner,traced_constrain,save)
        print("ORIGINAL:",json.dumps([original],ensure_ascii=False,indent=2))
        print("EFFECTIVE:",json.dumps(effective,ensure_ascii=False,indent=2))
        print("SQL VIEW COUNTS:",[len(wrapper["sql_views"](g)) for g in effective if g["sql_requested"]])
        print("RETRY ACCEPTED:",effective!=[original])
        print("Review coverage manually. No SQL generated/executed.")
    finally:
        assert before==[digest(ROOT/WRAPPER),digest(DEPLOY),digest(ROOT/HELPER)]
        print("\nCHECKOUT AND DEPLOYMENT INTACT",flush=True)

if __name__=="__main__":
    main()
