#!/usr/bin/env python3
"""AR28-A isolated acceptance. One pass; no changes to deployed files or SQL execution."""
import argparse
import hashlib
import re
import json
import runpy
import tempfile
import traceback
from pathlib import Path
from time import monotonic

from jsonschema import validate

BENCH=Path(__file__).resolve().parent
LIVE_REPO=Path("/opt/skynet-repo")
REL=Path("rag/agent/skynet-agent-v2/pipeline_wrapper.py")
DEPLOY=Path("/opt/haystack/pipelines/skynet-agent-v2/pipeline_wrapper.py")
EXPECTED="80b86dd994a16524bd67e6046280ccd9356a4ffb39c12276e7939dddcdfed10a"

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay",type=Path,help="Reuse the saved AR28 PostgreSQL traces; do not rerun successful cases")
    parser.add_argument("--frozen-followup",type=Path,help="Replay both PostgreSQL cases with archived retrieval and no new planning/search")
    args=parser.parse_args()
    if args.frozen_followup and not args.replay:parser.error("--frozen-followup requires --replay")
    before=(digest(LIVE_REPO/REL),digest(DEPLOY),digest(LIVE_REPO/"rag/agent/benchmark/ar06-run.py"))
    assert before[0]==before[1]==EXPECTED,"Unexpected deployed baseline"
    archive=Path(tempfile.mkdtemp(prefix="skynet-ar28-functional-"))
    print("TRACE:",archive,flush=True)
    try:
        wrapper=BENCH.parent/"skynet-agent-v2/pipeline_wrapper.py"
        for path in (wrapper,BENCH/"ar28-contract.py",Path(__file__)):
            compile(path.read_text(encoding="utf-8"),str(path),"exec")
        contract=runpy.run_path(str(BENCH/"ar28-contract.py"))
        legacy=runpy.run_path(str(BENCH/"ar06-planner.py"))
        anchors=legacy["R"]["anchors"]
        schema=contract["SCHEMA"]
        normalize=contract["normalize"]
        print("========== STATIC CONTRACT CONTROLS ==========",flush=True)
        def obj(operation,view="",query="PostgreSQL 18.7 statistics"):
            return {"operation":operation,"view":view,"query":query,
                    "question":"Synthetic contract fixture","product":"PostgreSQL","version":"18.7"}
        def test(parsed):
            validate(parsed,schema)
            return normalize(parsed,set(),anchors)
        plan,question=test({"clarification":"Indica la versión.","objectives":[]})
        assert not plan and question
        plan,question=test({"clarification":"","objectives":[obj("sql_projection","pg_stat_all_tables","PostgreSQL 18.7 pg_stat_all_tables pg_class statistics")]})
        assert plan[0]["view"]=="pg_stat_all_tables" and plan[0]["sql_requested"]
        plan,question=test({"clarification":"","objectives":[obj("unsupported_sql")]})
        assert plan[0]["operation"]=="unsupported_sql" and not plan[0]["sql_requested"]
        plan,_=test({"clarification":"","objectives":[obj("sql_projection","pg_class","SELECT relname FROM pg_class;")]})
        assert plan[0]["view"]=="pg_class" and plan[0]["search_repaired"] and plan[0]["query"]=="PostgreSQL 18.7 pg_class view columns definition"
        plan,_=test({"clarification":"","objectives":[obj("unsupported_sql","","SELECT relname FROM pg_class;")]})
        assert plan[0]["operation"]=="unsupported_sql" and plan[0]["search_repaired"] and not plan[0]["sql_requested"]
        for invalid in (
            {"clarification":"","objectives":[]},
            {"clarification":"","objectives":[obj("sql_projection","pg_stat_all_tables; DROP TABLE x")]},
            {"clarification":"","objectives":[obj("explain","pg_class")]},
            {"clarification":"","objectives":[obj("explain","","SELECT relname FROM pg_class;")]}
        ):
            try:
                test(invalid)
            except ValueError:
                continue
            raise AssertionError("Invalid contract accepted")
        print("PASS: structured routes, explicit view, deterministic search repair, clarification-only, unsupported operation and invalid inputs",flush=True)

        ns={"__name__":"ar28_probe","__file__":str(wrapper)}
        exec(compile(wrapper.read_text(encoding="utf-8"),str(wrapper),"exec"),ns)
        ns["BENCH"]=BENCH
        agent=object.__new__(ns["PipelineWrapper"])
        agent.setup()
        planning=agent.planner["make_plan"]
        prepare=agent.a["prepare"]
        state={"case":"","planning_calls":0,"retrievals":0}
        def dump(name,value):
            (archive/(state["case"]+"-"+name)).write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding="utf-8")
        def traced_planner(question,save,**kwargs):
            state["planning_calls"]+=1
            def traced_save(name,value):
                dump(name,value)
                save(name,value)
            try:
                plan,clarification=planning(question,traced_save,**kwargs)
                print("PLAN:",json.dumps(plan,ensure_ascii=False),flush=True)
                print("CLARIFICATION:",clarification,flush=True)
                return plan,clarification
            except Exception:
                detail=traceback.format_exc()
                dump("planning-error.json",detail)
                print(detail,flush=True)
                raise
        def traced_prepare(plan,raw,**kwargs):
            state["retrievals"]+=1
            status,windows,catalog=prepare(plan,raw,**kwargs)
            dump(f"retrieval-{state['retrievals']:02d}.json",{"plan":plan,"raw":raw,"status":status,"windows":windows,"catalog":catalog})
            print("RETRIEVAL STATUS:",json.dumps(status,ensure_ascii=False),flush=True)
            return status,windows,catalog
        agent.planner["make_plan"]=traced_planner
        agent.a["prepare"]=traced_prepare

        rows=[]
        def turn(label,history,question):
            state.update(case=label,planning_calls=0,retrievals=0)
            history=history+[{"role":"user","content":question}]
            print("\n========== "+label+" ==========",flush=True)
            tick=monotonic()
            parts=[]
            for part in agent.stream_answer(history):
                parts.append(part)
                print(part,end="",flush=True)
            answer="".join(parts)
            elapsed=round(monotonic()-tick,3)
            assert state["planning_calls"]==1,("Unexpected planning calls",label,state)
            row={"case":label,"seconds":elapsed,"planning_calls":state["planning_calls"],"planning_model_calls":0 if args.replay else state["planning_calls"],"retrieval_batches":state["retrievals"]}
            rows.append(row)
            dump("history.json",history+[{"role":"assistant","content":answer}])
            dump("summary.json",row)
            print("\nCASE:",json.dumps(row),flush=True)
            return history+[{"role":"assistant","content":answer}]

        if args.frozen_followup:
            # One combined check, no extra planning calls or live searches.
            # Keep the exact old requests/plans and raw tool responses.
            def read(folder,name):
                return json.loads((folder/name).read_text(encoding="utf-8"))
            literal=agent.a["R"]["literal"]
            select=ns["select_passages"]
            old=runpy.run_path(str(LIVE_REPO/REL))["select_passages"]
            toc=ns["toc_only"]
            assert toc("Table one ........ 1\nTable two ........ 2\nTable three ........ 3")
            assert not toc("A technical paragraph.\n"*15+"Table one ........ 1\nTable two ........ 2\nTable three ........ 3")
            shared=ns["shared_schema_for"]
            fixture={"scope":("postgresql","18.7"),"view":"pg_stat_user_tables","sources":["S1"]}
            cat={"S1":{"product":"postgresql","version":"18.7"}}
            goal={"product_key":"postgresql","version":"18.7","query":"pg_stat_user_tables columns","question":"Interpret the statistics"}
            assert shared(goal,[fixture],cat,literal)==fixture
            assert shared({**goal,"version":"17.12"},[fixture],cat,literal) is None
            assert shared({**goal,"version":""},[fixture],cat,literal) is None
            assert shared({**goal,"product_key":"oracle-db"},[fixture],cat,literal) is None
            assert shared({**goal,"query":"pg_stat_activity columns"},[fixture],cat,literal) is None
            assert shared(goal,[fixture],{"S1":{"product":"oracle-db","version":"19c"}},literal) is None
            print("PASS: TOC discrimination and schema reuse scope guards",flush=True)

            frozen=read(args.replay,"PG-VACUUM-retrieval-01.json")
            goal=frozen["plan"][0]
            docs=[(sid,block.split("\n",3)[3]) for sid,block in frozen["windows"][goal["id"]]]
            checks={
                "storage":r"reclaims?\s+storage\s+occupied\s+by\s+dead\s+tuples",
                "rewrite":r"rewrites?\s+the\s+entire\s+contents",
                "exclusive_lock":r"ACCESS\s+EXCLUSIVE",
                "normal_read_write":r"normal\s+reading\s+and\s+writing",
            }
            def markers(rows):
                body="\n".join(text for _,text in rows)
                return [name for name,pattern in checks.items() if re.search(pattern,body,re.I)]
            print("\n========== FROZEN PG RANKING ==========",flush=True)
            before_rank=old(docs,goal["query"],[],[],literal)
            after_rank=select(docs,goal["query"],[],[],literal)
            for label,rank in (("BASE",before_rank),("AR28-C",after_rank)):
                print(label,"MARKERS:",markers(rank),flush=True)
                for sid,body in rank:
                    print(" ",sid,frozen["catalog"][sid]["pages"],"TOC:",toc(body),markers([(sid,body)]),flush=True)
            assert set(markers(after_rank))==set(checks),"PG comparison evidence coverage still incomplete"
            assert all(not toc(body) for _,body in after_rank),"TOC still selected"
            print("PASS: previously lost evidence retained in selected passages (directed markers, not semantic acceptance)",flush=True)

            # Existing anchored result must preserve the exact definition.
            ora=read(args.replay,"ORA-600-retrieval-01.json")
            for g in ora["plan"]:
                oid=g["id"]
                if oid not in ora["windows"]:continue
                docs=[(sid,block.split("\n",3)[3]) for sid,block in ora["windows"][oid]]
                ranked=select(docs,g["query"],g["user_anchors"],ora["status"][oid].get("protected_sources",[]),literal)
                if "ORA-00600" in g["user_anchors"]:
                    assert ranked and re.search(r"(?im)^\s*ORA-00600\s*:",ranked[0][1]),"Lost ORA definition priority"
                    print("PASS: ORA official entry still first",ora["catalog"][ranked[0][0]]["pages"],flush=True)

            def replay_case(label,folder,case,expected):
                nonlocal planning
                original=read(folder,case+"-history.json")
                raw_plan=read(folder,case+"-structured-plan.json") if (folder/(case+"-structured-plan.json")).is_file() else read(args.replay,"PG-FOLLOWUP-structured-plan.json")
                assert original[-2]["role"]=="user" and original[-1]["role"]=="assistant"
                pending=list(expected)
                def replay_plan(question,save,explicit_user_text,legacy):
                    save("structured-plan.json",raw_plan)
                    plan,clarification=normalize(raw_plan,set(anchors(explicit_user_text)),anchors)
                    save("plan.json",{"objectives":plan,"clarification":clarification})
                    save("metrics.json",{"replayed":True,"model_calls":0,"seconds":0})
                    return plan,clarification
                def frozen_retrieve(plan):
                    if not pending:raise AssertionError("Unexpected retrieval batch")
                    trace=pending.pop(0)
                    def fingerprint(goals):
                        return [(g["id"],g["query"],g.get("product_key"),g.get("version")) for g in goals]
                    assert fingerprint(plan)==fingerprint(trace["plan"]),("Replay retrieval mismatch",fingerprint(plan),fingerprint(trace["plan"]))
                    return trace["raw"],[]
                planning=replay_plan
                agent.m["retrieve"]=frozen_retrieve
                turn(label,original[:-2],original[-2]["content"])
                assert not pending,"Expected retrieval batch not consumed"

            replay_case("PG-VACUUM-FROZEN",args.replay,"PG-VACUUM",[frozen])
            follow=args.frozen_followup
            replay_case("PG-FOLLOWUP-FROZEN",follow,"PG-FOLLOWUP-REPLAY",
                        [read(follow,"PG-FOLLOWUP-REPLAY-retrieval-01.json"),read(follow,"PG-FOLLOWUP-REPLAY-retrieval-02.json")])
        elif args.replay:
            # Inspect the exact first-turn retrieval, not a new random plan.
            frozen=json.loads((args.replay/"PG-VACUUM-retrieval-01.json").read_text(encoding="utf-8"))
            goal=frozen["plan"][0]
            docs=[(sid,block.split("\n",3)[3]) for sid,block in frozen["windows"][goal["id"]]]
            select=ns["select_passages"]
            literal=agent.a["R"]["literal"]
            checks={
                "storage":r"reclaims?\s+storage\s+occupied\s+by\s+dead\s+tuples",
                "rewrite":r"rewrites?\s+the\s+entire\s+contents",
                "exclusive_lock":r"ACCESS\s+EXCLUSIVE",
                "normal_read_write":r"normal\s+reading\s+and\s+writing",
            }
            def markers(rows):
                body="\n".join(text for _,text in rows)
                return [name for name,pattern in checks.items() if re.search(pattern,body,re.I)]
            def toc(text):
                return len(re.findall(r"\.{6,}\s*\d+",text))>=3
            def show(label,rows):
                print(label,"MARKERS:",markers(rows),flush=True)
                for sid,text in rows:
                    print(" ",sid,frozen["catalog"][sid]["file"],frozen["catalog"][sid]["pages"],"TOC:",toc(text),"MARKERS:",markers([(sid,text)]),flush=True)
                    for name,pattern in checks.items():
                        match=re.search(pattern,text,re.I)
                        if match:
                            snippet=text[max(0,match.start()-65):match.end()+180].replace("\n"," ")
                            print("   ",name,snippet,flush=True)
            print("\n========== FROZEN PG RETRIEVAL (NO INFERENCE) ==========",flush=True)
            print("ORIGINAL QUERY:",goal["query"],flush=True)
            show("ALL RETRIEVED WINDOWS",docs)
            ranked=select(docs,goal["query"],[],[],literal)
            show("CURRENT TOP 3",ranked)
            stop=set("a an and the of between in on for with what how is are does difference differences regarding documentation official technical information about versus vs".split())
            scope={x.casefold() for x in (goal["product"]+" "+goal["version"]).split()}
            compact=" ".join(x for x in re.findall(r"[\w$.+#/-]+",goal["query"]) if x.casefold() not in stop|scope)
            substantive=[item for item in docs if not toc(item[1])]
            if compact:
                print("COMPACT QUERY (TEST ONLY):",compact,flush=True)
                show("COMPACT TOP 3",select(docs,compact,[],[],literal))
            if substantive:
                show("WITHOUT TOC WINDOWS (TEST ONLY)",select(substantive,goal["query"],[],[],literal))
                if compact:
                    show("COMPACT WITHOUT TOC (TEST ONLY)",select(substantive,compact,[],[],literal))
            print("Text markers are diagnostic probes, not a semantic oracle; no ranking change is promoted by this comparison.",flush=True)

            raw_plan=json.loads((args.replay/"PG-FOLLOWUP-structured-plan.json").read_text(encoding="utf-8"))
            previous=json.loads((args.replay/"PG-FOLLOWUP-history.json").read_text(encoding="utf-8"))
            assert previous[-2]["role"]=="user" and previous[-1]["role"]=="assistant"
            print("\n========== EXACT FAILED PLAN REPLAY ==========",flush=True)
            print("ARCHIVED STRUCTURED PLAN:",json.dumps(raw_plan,ensure_ascii=False),flush=True)
            def replay_planning(question,save,explicit_user_text,legacy):
                save("structured-plan.json",raw_plan)
                plan,clarification=normalize(raw_plan,set(anchors(explicit_user_text)),anchors)
                save("plan.json",{"objectives":plan,"clarification":clarification})
                save("metrics.json",{"replayed":True,"model_calls":0,"seconds":0})
                return plan,clarification
            planning=replay_planning
            turn("PG-FOLLOWUP-REPLAY",previous[:-2],previous[-2]["content"])
        else:
            # Reuse known failures for focused regression; no expected answer
            # or required-column oracle enters any model request.
            turn("ORA-600",[],"¿Cómo resuelvo un ORA-600?")
            pg=turn("PG-VACUUM",[],"En PostgreSQL 18.7, ¿qué diferencia hay entre VACUUM y VACUUM FULL? Explica sus implicaciones sobre el almacenamiento, los bloqueos y la disponibilidad del servicio. Consulta la documentación oficial local.")
            turn("PG-FOLLOWUP",pg,"¿Y cómo puedo comprobar si mis tablas necesitan VACUUM? Dame consultas SQL de solo lectura y explica cómo interpretar sus resultados.")
            turn("ORACLE-SQL",[],"En Oracle 19c, dame una consulta de solo lectura de V$ROLLSTAT que muestre el identificador de segmento, estado y número de transacciones activas. Verifica las columnas con documentación local.")
            turn("NEGATIVE",[],"En Oracle 19c, ¿cuál es la causa y acción oficial de ORA-99999? Consulta la documentación oficial local.")
            turn("UNAVAILABLE",[],"¿Cuál es la causa oficial de ORA-01552 en Oracle 23c y qué acción recomienda la documentación oficial de esa versión?")
            turn("SOLARIS",[],"En Solaris 11.3, ¿qué diferencia hay entre un snapshot y un clone de ZFS? Consulta la documentación oficial local.")
        (archive/"summary.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")
        print("\nRESULTS:",archive,flush=True)
        print(json.dumps(rows,ensure_ascii=False,indent=2),flush=True)
        print("Transport/contract completion is not semantic acceptance. Review actual answers. No SQL executed.",flush=True)
    finally:
        assert before==(digest(LIVE_REPO/REL),digest(DEPLOY),digest(LIVE_REPO/"rag/agent/benchmark/ar06-run.py"))
        print("CHECKOUT AND DEPLOYMENT INTACT",flush=True)

if __name__=="__main__":
    main()
