#!/usr/bin/env python3
"""AR29-C: isolated targeted automatic fallback acceptance; no deployment."""
import argparse
import hashlib
import json
import runpy
import tempfile
from pathlib import Path
from time import monotonic

BENCH=Path(__file__).resolve().parent
REL=Path("rag/agent/skynet-agent-v2/pipeline_wrapper.py")
REPO=Path("/opt/skynet-repo")
DEPLOY=Path("/opt/haystack/pipelines/skynet-agent-v2/pipeline_wrapper.py")
EXPECTED="f743e7c70ba8e5d5069ee8dd8dfac0859e898a9e9e8c1742cebb319cdb0323fe"

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case",choices=["AUTO-DATAPUMP","LOCAL-PG-SUFFICIENT","LOCAL-ONLY-NEGATIVE"])
    args=parser.parse_args()
    before=(digest(REPO/REL),digest(DEPLOY),digest(REPO/"rag/agent/benchmark/ar28-contract.py"),digest(REPO/"rag/agent/benchmark/ar29-web.py"))
    assert before[0]==before[1]==EXPECTED,"Unexpected deployed AR29-A/B baseline"
    out=Path(tempfile.mkdtemp(prefix="skynet-ar29-auto-"))
    print("TRACE:",out,flush=True)
    try:
        wrapper=BENCH.parent/"skynet-agent-v2/pipeline_wrapper.py"
        for path in (wrapper,BENCH/"ar29-web.py",Path(__file__)):
            compile(path.read_text(encoding="utf-8"),str(path),"exec")
        web=runpy.run_path(str(BENCH/"ar29-web.py"))
        def user(text):
            return {"role":"user","content":text}
        allowed=web["automatic_allowed"]
        goal={"product_key":"oracle-db","version":"","operation":"explain",
              "query":"Oracle Data Pump Export expdp TABLES parameter syntax examples"}
        question="explicamos como exportar solo determinadas tablas de un esquema oracle"
        assert allowed([user(question)],goal,["oracle-db"])[0]
        for q in (
            question+". Solo local.",
            question+". Consulta documentación oficial local.",
            question+". Sin buscar en Internet.",
            question+". No utilices Internet.",
            question+" en mi servidor",
            question+" token=fictitious_test",
            question+" esquema geper_dba",
            question+" 192.0.2.1",
            question+"\nlog de prueba",
            question+" última versión",
        ):
            assert not allowed([user(q)],goal,["oracle-db"])[0],q
        assert not allowed([user(question),{"role":"assistant","content":"Respuesta"},user(question)],goal,["oracle-db"])[0]
        assert not allowed([{**user(question),"files":[{"name":"synthetic"}]}],goal,["oracle-db"])[0]
        assert not allowed([user(question)],{**goal,"operation":"sql_projection"},["oracle-db"])[0]
        assert not allowed([user(question)],{**goal,"version":"19c"},["oracle-db"])[0]
        assert not allowed([user(question)],{**goal,"query":"Oracle export geper_dba"},["oracle-db"])[0]
        assert not allowed([user(question)],goal,["oracle-db","postgresql"])[0]
        assert not allowed([user(question)],goal,[])[0]
        assert web["explicit_request"]([user("Solo local."),user("web: Oracle Data Pump")])[0]=="blocked"
        assert web["explicit_request"]([user("web: Oracle 19c Data Pump")])[0]=="web"
        print("PASS: public standalone auto eligibility, local-only, private/history/attachments, version and SQL guards",flush=True)

        ns={"__name__":"ar29_auto_probe","__file__":str(wrapper)}
        exec(compile(wrapper.read_text(encoding="utf-8"),str(wrapper),"exec"),ns)
        ns["BENCH"]=BENCH
        scope_decision=ns["local_scope_decision"]
        sample={"S1":{"product":"oracle-db","version":"19c"},
                "S2":{"product":"oracle-db","version":"12.2"},
                "S3":{"product":"oracle-db","version":"19c"}}
        assert scope_decision(goal,"complete",["S1","S2"],sample)==("partial","mixed_local_versions")
        assert scope_decision(goal,"complete",["S1","S3"],sample)==("complete",None)
        assert scope_decision({**goal,"version":"19c"},"complete",["S1"],sample)==("complete",None)
        assert scope_decision(goal,"insufficient",[],sample)==("insufficient",None)
        assert scope_decision(goal,"partial",["S1","S2"],sample)==("partial",None)
        print("PASS: mixed-release scope gate; homogeneous and prior abstention decisions preserved",flush=True)
        agent=object.__new__(ns["PipelineWrapper"])
        agent.setup()
        planning=agent.planner["make_plan"]
        retrieve=agent.m["retrieve"]
        prepare=agent.a["prepare"]
        fetch=agent.fetch_web
        rank=agent.web_passages
        state={}
        def dump(name,value):
            (out/(state["case"]+"-"+name)).write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding="utf-8")
        def traced_plan(question,save,**kwargs):
            state["planning"]+=1
            def record(name,value):
                dump("plan-"+name,value)
                save(name,value)
            result=planning(question,record,**kwargs)
            print("PLAN:",json.dumps(result,ensure_ascii=False),flush=True)
            return result
        def traced_local(goals):
            state["local"]+=1
            return retrieve(goals)
        def traced_prepare(goals,raw,**kwargs):
            result=prepare(goals,raw,**kwargs)
            status,windows,catalog=result
            dump(f"local-{state['local']:02d}.json",{"plan":goals,"status":status,"windows":windows,"catalog":catalog})
            print("LOCAL STATUS:",json.dumps(status,ensure_ascii=False),flush=True)
            return result
        def traced_web(goal):
            state["web"]+=1
            data=fetch(goal)
            dump(f"web-{state['web']:02d}.json",data)
            print("WEB:",json.dumps({"query":data["query"],"scope":data["scope"],
                "pages":[{"id":p["id"],"url":p["url"]} for p in data["pages"]],
                "seconds":data["seconds"]},ensure_ascii=False),flush=True)
            return data
        def traced_rank(pages,query):
            result=rank(pages,query)
            dump(f"web-passages-{state['web']:02d}.json",result)
            return result
        agent.planner["make_plan"]=traced_plan
        agent.m["retrieve"]=traced_local
        agent.a["prepare"]=traced_prepare
        agent.fetch_web=traced_web
        agent.web_passages=traced_rank

        results=[]
        def turn(case,q,expected):
            state.clear()
            state.update(case=case,planning=0,local=0,web=0)
            print("\n========== "+case+" ==========",flush=True)
            t=monotonic()
            parts=[]
            for piece in agent.stream_answer([user(q)]):
                parts.append(piece)
                print(piece,end="",flush=True)
            answer="".join(parts)
            common=state["planning"]==1 and state["local"]==1
            if expected=="fallback":
                passed=common and state["web"]==1 and "Ampliación automática" in answer and "Fuentes web consultadas" in answer
            elif expected=="local":
                passed=common and state["web"]==0 and "Fuentes locales suministradas" in answer and "Respuesta local parcial" not in answer
            else:
                passed=common and state["web"]==0 and "No se ha recuperado una coincidencia exacta" in answer
            row={**state,"seconds":round(monotonic()-t,3),"route_contract_pass":passed}
            dump("answer.json",{"question":q,"answer":answer,"metrics":row})
            results.append(row)
            print("\nCASE:",json.dumps(row,ensure_ascii=False),flush=True)
        cases=[
            ("AUTO-DATAPUMP",question,"fallback"),
            ("LOCAL-PG-SUFFICIENT","En PostgreSQL 18.7, ¿qué diferencia hay entre VACUUM y VACUUM FULL en almacenamiento y bloqueos?","local"),
            ("LOCAL-ONLY-NEGATIVE","En Oracle 19c, ¿cuál es la causa y acción oficial de ORA-99999? Consulta únicamente documentación oficial local.","blocked"),
        ]
        for case,q,expected in cases:
            if args.case is None or args.case==case:
                turn(case,q,expected)
        (out/"summary.json").write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding="utf-8")
        print("\nRESULTS:",out,flush=True)
        print(json.dumps(results,ensure_ascii=False,indent=2),flush=True)
        print("Route checks are not semantic acceptance. Review actual answers.",flush=True)
        assert all(row["route_contract_pass"] for row in results),"One or more automatic routing controls failed"
    finally:
        assert before==(digest(REPO/REL),digest(DEPLOY),digest(REPO/"rag/agent/benchmark/ar28-contract.py"),digest(REPO/"rag/agent/benchmark/ar29-web.py"))
        print("CHECKOUT AND DEPLOYMENT INTACT",flush=True)

if __name__=="__main__":
    main()
