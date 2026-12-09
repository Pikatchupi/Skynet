#!/usr/bin/env python3
"""AR29-A: isolated static + live explicit-web acceptance, no service changes."""
import argparse
import hashlib
import re
import json
import runpy
import tempfile
import traceback
from pathlib import Path
from time import monotonic

BENCH=Path(__file__).resolve().parent
REL=Path("rag/agent/skynet-agent-v2/pipeline_wrapper.py")
REPO=Path("/opt/skynet-repo")
DEPLOY=Path("/opt/haystack/pipelines/skynet-agent-v2/pipeline_wrapper.py")
EXPECTED="efbff1e65194009e91df551cb1fb7b64ce834cc11960e4c8dbdf9ad6f760b528"

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--replay',type=Path,help='Reuse archived Oracle and PG plans/pages; generate only the previously failed PG answer')
    args=parser.parse_args()
    before=(digest(REPO/REL),digest(DEPLOY),digest(REPO/"rag/agent/benchmark/ar28-contract.py"))
    assert before[0]==before[1]==EXPECTED,"Unexpected deployed AR28-C baseline"
    out=Path(tempfile.mkdtemp(prefix="skynet-ar29-web-"))
    print("TRACE:",out,flush=True)
    try:
        wrapper=BENCH.parent/"skynet-agent-v2/pipeline_wrapper.py"
        for path in (wrapper,BENCH/"ar29-web.py",Path(__file__)):
            compile(path.read_text(encoding="utf-8"),str(path),"exec")
        web=runpy.run_path(str(BENCH/"ar29-web.py"))
        def user(text):
            return {"role":"user","content":text}
        request=web["explicit_request"]
        print("========== STATIC CONTROLS ==========",flush=True)
        assert request([user("Explica Data Pump en Oracle 19c")])[0]=="local"
        assert request([user("web: Oracle 19c Data Pump TABLES")])[0]=="web"
        assert request([user("Busca en Internet Oracle 19c Data Pump")])[0]=="web"
        assert request([user("Usa únicamente documentación oficial local"),user("web: Oracle 19c Data Pump")])[0]=="blocked"
        assert request([user("web: Oracle 19c sin consultar internet")])[0]=="blocked"
        assert request([user("web: Oracle 19c password=fictitious_test")])[0]=="blocked"
        assert request([user("web: Oracle 19c en 192.0.2.5")])[0]=="blocked"
        assert request([user("web: Oracle 19c\nlog privado")])[0]=="blocked"
        assert request([user("web: site:example.org Oracle")])[0]=="blocked"
        scope=web["scope_for"]("oracle-db","19c","Data Pump TABLES")
        admitted=web["admitted_url"]
        good="https://docs.oracle.com/en/database/oracle/oracle-database/19/sutil/oracle-data-pump-export-utility.html"
        assert admitted(good+"?tracking=x#section",scope)==good
        for bad in (
            good.replace("https:","http:"),
            good.replace("docs.oracle.com","docs.oracle.com.example.org"),
            good.replace("/19/","/12.2/"),
            good.replace("/19/","/19/../12.2/"),
            good.replace("/19/","/19/%2e%2e/12.2/"),
            good.replace("docs.oracle.com","fake@docs.oracle.com"),
            good.replace("docs.oracle.com","docs.oracle.com:444"),
            "https://127.0.0.1/admin.html",
            "https://docs.oracle.com/en/database/oracle/oracle-database/19/sutil/manual.pdf",
        ):
            assert admitted(bad,scope) is None,bad
        for scope_args in (("oracle-db","23c","Data Pump"),("solaris","11.3","ZFS"),("postgresql","18","latest patch CVE")):
            try:
                web["scope_for"](*scope_args)
            except ValueError:
                continue
            raise AssertionError("Unsupported scope accepted")
        pg=web["scope_for"]("postgresql","18.7","VACUUM")
        assert pg["reference_only"] and pg["prefix"]=="/docs/18/"
        assert web["scope_for"]("oracle-db","","Data Pump")["reference_only"]
        print("PASS: explicit opt-in, local-only/secret guards, official HTTPS/version URL scope, no patch/latest claims",flush=True)

        ns={"__name__":"ar29_probe","__file__":str(wrapper)}
        exec(compile(wrapper.read_text(encoding="utf-8"),str(wrapper),"exec"),ns)
        ns["BENCH"]=BENCH
        agent=object.__new__(ns["PipelineWrapper"])
        agent.setup()
        planning=agent.planner["make_plan"]
        retrieve=agent.m["retrieve"]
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
        def traced_local(plan):
            state["local"]+=1
            return retrieve(plan)
        def traced_web(goal):
            state["web"]+=1
            try:
                result=fetch(goal)
                dump(f"web-{state['web']:02d}.json",result)
                state["pages"]+=len(result["pages"])
                print("WEB:",json.dumps({"scope":result["scope"],"seconds":result["seconds"],
                    "query":result["query"],"candidates":result["candidate_count"],
                    "pages":[{k:p[k] for k in ("id","url","scope","sha256","retrieved_at")} for p in result["pages"]],
                    "errors":result["errors"]},ensure_ascii=False),flush=True)
                return result
            except Exception:
                detail=traceback.format_exc()
                dump(f"web-error-{state['web']:02d}.json",detail)
                print(detail,flush=True)
                raise
        def traced_rank(pages,query):
            result=rank(pages,query)
            dump(f"passages-{state['web']:02d}.json",result)
            print("SELECTED WEB PASSAGES:",[(p["id"],len(p["text"])) for p in result],flush=True)
            return result
        agent.planner["make_plan"]=traced_plan
        agent.m["retrieve"]=traced_local
        agent.fetch_web=traced_web
        agent.web_passages=traced_rank

        results=[]
        def turn(case,history,route,expected_scope=None):
            state.clear()
            state.update(case=case,planning=0,local=0,web=0,pages=0)
            print("\n========== "+case+" ==========",flush=True)
            t=monotonic()
            parts=[]
            for piece in agent.stream_answer(history):
                parts.append(piece)
                print(piece,end="",flush=True)
            answer="".join(parts)
            if route=="blocked":
                passed=state["planning"]==state["local"]==state["web"]==0 and "No voy" not in answer and ("fuentes locales" in answer or "consulta pública breve" in answer)
            elif route=="web":
                passed=state["planning"]==1 and state["local"]==0 and 1<=state["web"]<=2 and state["pages"]>0 and "Fuentes web consultadas" in answer and expected_scope in answer
            else:
                passed=state["planning"]==1 and state["local"]==1 and state["web"]==0 and "No se ha recuperado una coincidencia exacta" in answer
            row={**state,"seconds":round(monotonic()-t,3),"route_contract_pass":passed}
            dump("answer.json",{"history":history,"answer":answer,"metrics":row})
            results.append(row)
            print("\nCASE:",json.dumps(row,ensure_ascii=False),flush=True)
        if args.replay:
            # Do not repeat external searches, planning inference or the
            # already successful Oracle generation. Exact archived page text.
            def load(case,suffix):
                return json.loads((args.replay/(case+"-"+suffix+".json")).read_text(encoding="utf-8"))
            contract=runpy.run_path(str(BENCH/"ar28-contract.py"))
            anchors=agent.a["R"]["anchors"]
            def frozen(case):
                history=load(case,"answer")["history"]
                mode,question=request(history)
                assert mode=="web"
                parsed=load(case,"plan-structured-plan")
                plan,clarification=contract["normalize"](parsed,set(anchors(question)),anchors)
                plan=agent.a["constrain_plan"](plan,question)
                assert len(plan)==1 and plan[0]["operation"]=="explain"
                goal=plan[0]
                data=load(case,"web-01")
                expected=web["scope_for"](goal.get("product_key"),goal["version"],goal["query"])
                assert data["scope"]==expected
                assert data["query"]=="site:"+expected["host"]+expected["prefix"]+" "+goal["query"]
                assert all(web["admitted_url"](p["url"],expected)==p["url"] and p["scope"]==expected["label"] for p in data["pages"])
                return history,plan,clarification,parsed,data
            print("\n========== FROZEN ORACLE RANKING REGRESSION ==========",flush=True)
            _,op,_,_,oracle=frozen("WEB-ORACLE")
            old=load("WEB-ORACLE","passages-01")
            new=rank(oracle["pages"],op[0]["query"])
            assert old==new,"Changed the already successful Oracle selection"
            print("PASS: identical Oracle passages, no inference or search",flush=True)

            history,plan,clarification,parsed,data=frozen("WEB-PG")
            old=load("WEB-PG","passages-01")
            new=rank(data["pages"],plan[0]["query"])
            checks={
                "full":r"VACUUM\s+FULL",
                "exclusive_lock":r"ACCESS\s+EXCLUSIVE",
                "concurrent_operations":r"production database operations|continue to function normally",
                "reuse":r"future reuse|re-use|reusable",
                "rewrite":r"writing a complete new version|new version of the table file",
                "extra_space":r"extra disk space",
            }
            def markers(passages):
                body="\n".join(p["text"] for p in passages)
                return [k for k,pattern in checks.items() if re.search(pattern,body,re.I)]
            print("\n========== FROZEN PG RANKING ==========",flush=True)
            print("QUERY:",plan[0]["query"],flush=True)
            print("BASE:",[p["id"] for p in old],markers(old),flush=True)
            print("CANDIDATE:",[p["id"] for p in new],markers(new),flush=True)
            for p in new:
                print("PASSAGE",p["id"],markers([p]),flush=True)
                print(p["text"],flush=True)
            assert len(new)<=4
            assert set(markers(new))==set(checks),"Required comparison evidence still missing; stop before generation"
            print("PASS: frozen evidence coverage (directed markers, not semantic acceptance)",flush=True)

            # The replay retains the same current user question and strict
            # output schema. Instrument only the local generation, not I/O.
            def replay_plan(question,save,**kwargs):
                save("structured-plan.json",parsed)
                save("metrics.json",{"replayed":True,"model_calls":0,"seconds":0})
                return contract["normalize"](parsed,set(anchors(kwargs["explicit_user_text"])),anchors)
            def replay_fetch(goal):
                assert goal["id"]==plan[0]["id"] and goal["query"]==plan[0]["query"]
                return {**data,"seconds":0.0}
            def forbidden_local(goals):
                raise AssertionError("Unexpected local retrieval during frozen web replay")
            planning=replay_plan
            fetch=replay_fetch
            retrieve=forbidden_local
            turn("WEB-PG-REPLAY",history,"web",data["scope"]["label"])
            results[-1].update(planning_model_calls=0,live_web_calls=0)
            (out/"summary.json").write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding="utf-8")
            print("RESULTS:",out,flush=True)
            print(json.dumps(results,ensure_ascii=False,indent=2),flush=True)
            assert results[-1]["route_contract_pass"],"PG response still not accepted"
            print("Review semantic answer; do not treat marker coverage as factual certification.",flush=True)
            return

        # Tests use public synthetic topics only. No expected answer is passed
        # to Gemma; review actual content and selected page bodies after run.
        turn("LOCAL-POLICY",[user("Utiliza exclusivamente documentación oficial local."),user("web: Oracle 19c Data Pump")],"blocked")
        turn("PRIVATE-QUERY",[user("web: Oracle 19c token=fictitious_test")],"blocked")
        turn("WEB-ORACLE",[user("web: Oracle Database 19c, ¿cómo exportar solo determinadas tablas de un esquema con Data Pump? Incluye un ejemplo de expdp.")],"web","Oracle Database 19c")
        turn("WEB-PG",[user("Busca en Internet PostgreSQL 18, ¿qué diferencia hay entre VACUUM y VACUUM FULL en almacenamiento y bloqueos?")],"web","PostgreSQL 18 (rama mayor)")
        turn("LOCAL-NEGATIVE",[user("En Oracle 19c, ¿cuál es la causa y acción oficial de ORA-99999? Consulta la documentación oficial local.")],"local")
        (out/"summary.json").write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding="utf-8")
        print("\nRESULTS:",out,flush=True)
        print(json.dumps(results,ensure_ascii=False,indent=2),flush=True)
        print("Route/transport/provenance checks are not semantic acceptance. Review actual answers.",flush=True)
        assert all(row["route_contract_pass"] for row in results),"One or more route controls failed"
    finally:
        assert before==(digest(REPO/REL),digest(DEPLOY),digest(REPO/"rag/agent/benchmark/ar28-contract.py"))
        print("CHECKOUT AND DEPLOYMENT INTACT",flush=True)

if __name__=="__main__":
    main()
