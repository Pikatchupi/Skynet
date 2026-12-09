#!/usr/bin/env python3
"""Integrated V3 candidate acceptance, isolated; no DB commands or deployment."""
import argparse
import contextlib
import io
import json
import runpy
import tempfile
import threading
import time
from pathlib import Path

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("--archive",type=Path,help="Inspect frozen V3 failure and run only unresolved turns")
parser.add_argument("--blockers",type=Path,help="Inspect latest D1/D2/C1 archive and replay only C1 with its original plan")
parser.add_argument("--contrast-replay",type=Path,help="Replay exact archived C1 generation without inference or external I/O")
args=parser.parse_args()
if sum(x is not None for x in (args.archive,args.blockers,args.contrast_replay))>1:
    parser.error("Select only one archive/replay option")

ROOT=Path(__file__).resolve().parents[1]
BENCH=ROOT/"benchmark"
WRAPPER=ROOT/"skynet-agent-v2/pipeline_wrapper.py"
for p in (WRAPPER,BENCH/"ar28-contract.py",BENCH/"ar29-web.py",BENCH/"ar32-controller.py",Path(__file__)):
    compile(p.read_text(),str(p),"exec")
print("SYNTAX PASS",flush=True)
ns={"__name__":"v3_acceptance","__file__":str(WRAPPER)}
exec(compile(WRAPPER.read_text(),str(WRAPPER),"exec"),ns)
ns["BENCH"]=BENCH
agent=object.__new__(ns["PipelineWrapper"])
agent.setup()
c,w,r=agent.controller,agent.web,agent.a["R"]
catalog=agent.a["PRODUCT_CATALOG"]
def u(s):return {"role":"user","content":s}
def a(s):return {"role":"assistant","content":s}
history=[u("En PostgreSQL 18, explica los índices GIN y GiST."),a("Explicación inicial."),u("Contrástalo con la documentación oficial en Internet.")]
scope=c["scope_context"](history,r,catalog)
products=r["products"](scope,catalog)
goal={"id":"O01","operation":"explain","product_key":"postgresql","version":"18","query":"PostgreSQL 18 GIN GiST indexes","route":"both"}
assert "PostgreSQL 18" in scope
assert c["external_allowed"](history,goal,products,w,True,"")[0],c["external_allowed"](history,goal,products,w,True,"")
assert not c["external_allowed"]([u("No utilices Internet.")]+history,goal,products,w,True,"")[0]
assert not c["external_allowed"]([u("Servidor 192.168.1.1")]+history,goal,products,w,True,"")[0]
assert not c["external_allowed"](history,goal,products,w,False,"")[0]
assert c["route_for"]({"operation":"sql_projection","route":"web"},[])=="local"
switch=c["scope_context"]([u("Oracle 19c"),a("OK"),u("PostgreSQL 18")],r,catalog)
assert "Oracle" not in switch and "PostgreSQL 18" in switch
ds=w["discovery_scope"]("postgresql","18",goal["query"])
assert w["admitted_url"]("https://dba.stackexchange.com/questions/123/example",ds)
assert not w["admitted_url"]("https://dba.stackexchange.com/users/123",ds)
assert not w["admitted_url"]("https://example.com/questions/123/example",ds)
os=w["scope_for"]("postgresql","18",goal["query"])
assert not w["admitted_url"]("https://www.postgresql.org/docs/17/indexes.html",os)
system,schema=c["planner_contract"](agent.planner)
assert "route" in schema["properties"]["objectives"]["items"]["required"]
assert "route" not in agent.planner["SCHEMA"]["properties"]["objectives"]["items"]["required"]
print("POLICY/SCOPE/SCHEMA PASS",flush=True)

# New literal-quote gate: deterministic fixtures, no network or model.
original_passages=agent.web_passages
agent.web_passages=lambda pages,query:[{"id":p["id"],"text":p["text"]} for p in pages]
premise="A synthetic authoritative passage explicitly supports this test assertion."
data={"scope":{"label":"fixture","reference_only":False},"pages":[],"seconds":0,"candidate_count":0}
groups=[{"source_ids":["S1"],"text":premise,"scope":[{"id":"S1","product":"postgresql","version":"18.7"}]}]
local={"S1":{"file":"synthetic-fixture.pdf","pages":[1],"product":"postgresql","version":"18.7"}}
g={**goal,"user_anchors":[],"question":"Contrasta la afirmación sintética con la referencia oficial."}
def replay(result):
    metrics={}
    iterator=agent.answer_web([g],"","PostgreSQL 18",lambda *args,**kw:result,metrics,time.monotonic(),
        show_heading=False,log=False,combined=True,local_groups=groups,local_catalog=local,
        prefetched=data,contrast=True,version_context="PostgreSQL 18")
    chunks=[]
    while True:
        try:chunks.append(next(iterator))
        except StopIteration as stop:return bool(stop.value),"".join(chunks),metrics
valid={"decision":"complete","answer":"Synthetic acceptance fixture.","source_ids":["S1"],
       "contrast_status":"corroborated","reference_id":"S1","reference_quote":premise}
accepted=replay(valid)
assert accepted[0],accepted
bad_quote=replay({**valid,"reference_quote":"An invented quote that is absent from the source."})
assert not bad_quote[0] and any(e.get("detail")=="contrast_without_literal_reference" for e in bad_quote[2].get("web_errors",[])),bad_quote
bad_source=replay({**valid,"source_ids":["C1"]})
assert not bad_source[0] and any(e.get("detail")=="contrast_without_authoritative_evidence" for e in bad_source[2].get("web_errors",[])),bad_source
unresolved=replay({**valid,"contrast_status":"unresolved","reference_id":"","reference_quote":""})
assert unresolved[0] and unresolved[2]["web"][-1]["decision"]=="partial",unresolved
inconsistent=replay({**valid,"decision":"insufficient"})
assert inconsistent[0] and inconsistent[2]["web"][-1]["decision"]=="partial",inconsistent
assert inconsistent[2]["web"][-1]["decision_reconciliation"]=="usable_literal_contrast_partial",inconsistent
invalid_inconsistent=replay({**valid,"decision":"insufficient","reference_quote":"An invented quote that is absent from the source."})
assert not invalid_inconsistent[0] and any(e.get("detail")=="contrast_without_literal_reference" for e in invalid_inconsistent[2].get("web_errors",[])),invalid_inconsistent
empty_insufficient=replay({**valid,"decision":"insufficient","answer":"","source_ids":[],"contrast_status":"unresolved","reference_id":"","reference_quote":""})
assert not empty_insufficient[0] and empty_insufficient[2]["web"][-1]["decision"]=="insufficient",empty_insufficient
agent.web_passages=original_passages
print("CONTRAST STRUCTURAL GATE PASS (synthetic; not semantic validation)",flush=True)
try:
    w["retrieve"]("postgresql","18",goal["query"],"community")
except ValueError as exc:
    assert str(exc)=="community_provider_not_authorized",exc
else:
    raise AssertionError("Unauthorized community provider not blocked")
print("COMMUNITY PROVIDER POLICY PASS",flush=True)

if args.contrast_replay:
    root=args.contrast_replay
    def saved(kind):
        return json.loads((root/f"C1-{kind}-01.json").read_text())
    archived=saved("generation")
    payload=json.loads(archived["request"]["messages"][-1]["content"])
    result=json.loads(archived["response"]["choices"][0]["message"]["content"])
    old,old_clarification=saved("plan")
    hist=saved("turn")["history"]
    q=hist[-1]["content"]
    scope=c["scope_context"](hist,r,catalog)
    products=r["products"](scope,catalog)
    plan=c["normalize_turn"](agent.a["constrain_plan"](old,scope),q,products)
    assert len(plan)==1 and plan[0]["route"]=="contrast" and plan[0]["require_community"],plan
    assert c["clarification_state"](old_clarification,plan,q)[0]==""
    assert payload["question"]==q
    assert result["decision"]=="insufficient" and result["contrast_status"]=="contradicted",result
    groups=payload["local_evidence"]
    official=payload["official_web_evidence"]
    data=saved("external-official")
    discovery=saved("external-community")
    assert not discovery["pages"],"Expected original blocked community response"
    status,windows,source_catalog=saved("prepared")
    def forbid(*a,**kw):
        raise AssertionError("Replay must not call network or inference")
    agent.fetch_web=forbid
    agent.c["call"]=forbid
    agent.web_passages=lambda pages,query:official
    ns["protect_document_sections"]=lambda pages,query,selected:selected
    def replay_actual(value):
        metrics={}
        output="".join(agent.answer_web(plan,"",q,lambda *a,**kw:value,metrics,time.monotonic(),
            show_heading=False,log=False,combined=True,local_groups=groups,local_catalog=source_catalog,
            prefetched=data,discovery=discovery,contrast=True,version_context=scope,
            allow_local_only=True,require_community=True))
        return output,metrics
    output,metrics=replay_actual(result)
    print("========== EXACT ARCHIVED CONTRAST ==========")
    print(output)
    print(json.dumps(metrics,ensure_ascii=False,indent=2))
    entry=metrics["web"][-1]
    assert entry["decision"]=="partial" and entry["contrast_status"]=="contradicted",metrics
    assert entry["decision_reconciliation"]=="usable_literal_contrast_partial",metrics
    assert entry["community_unfulfilled"] and entry["community_pages"]==0,metrics
    assert result["answer"] in output and result["reference_quote"] in output,output
    rejected,negative=replay_actual({**result,"reference_quote":"This fabricated sentence is absent from the archived documentation."})
    assert result["answer"] not in rejected
    assert any(e.get("detail")=="contrast_without_literal_reference" for e in negative.get("web_errors",[])),negative
    print("ARCHIVED CONTRAST PARTIAL PASS; invented citation rejected; no inference or network")
    print("Community research remains unfulfilled; no live or semantic acceptance claimed.")
    raise SystemExit(0)

# Reuse the failed execution, not invented successful answers. The test
# oracle remains entirely outside the production prompt.
def frozen(case,kind):
    return json.loads((args.archive/f"{case}-{kind}-01.json").read_text())

def frozen_plan(case):
    turn=frozen(case,"turn")
    old,clarification=frozen(case,"plan")
    hist=turn["history"]
    q=hist[-1]["content"]
    scope=c["scope_context"](hist,r,catalog)
    products=r["products"](scope,catalog)
    scoped=agent.a["constrain_plan"](old,scope)
    return hist,q,scoped,c["normalize_turn"](scoped,q,products),products

if args.archive:
    print("========== FROZEN AUDIT ==========",flush=True)
    for name in ("D2","P1","P2","C1"):
        for path in sorted(args.archive.glob(f"{name}-external-*.json")):
            if "-request-" in path.name:continue
            data=json.loads(path.read_text())
            print("ARCHIVED WEB",path.name,"pages",[(p["id"],p["url"]) for p in data.get("pages",[])],
                  "candidates",data.get("candidate_count"),"errors",data.get("errors",[]),flush=True)
    for name in ("D1","D2","P2","C1"):
        hist,q,old,plan,products=frozen_plan(name)
        kind=c["request_kind"](q)
        system,contract=c["planner_contract"](agent.planner,q,products)
        print(name,"kind",kind,"old",len(old),"new",len(plan),
              "routes",[g.get("route") for g in plan],flush=True)
        if name in ("D1","D2"):
            assert kind=="step" and len(plan)==1 and plan[0]["operation"]=="explain",plan
            assert contract["properties"]["objectives"]["maxItems"]==1
            status,windows,source_catalog=frozen(name,"prepared")
            for g in old:
                if g["operation"]!="sql_projection":continue
                docs=[(sid,block.split("\n",3)[3]) for sid,block in windows.get(g["id"],[])]
                view=g["view"]
                section=agent.b["extract"](view,"oracle",docs)
                headers=[(sid,h[1]) for sid,body in docs for h in agent.b["ORACLE_HEAD"].finditer(body) if h[1]==view]
                print("SQL ARCHIVE",g["id"],view,"exact_headers",headers,
                      "extracted_columns",list(section[2]) if section else [],flush=True)
            docs=[(sid,txt) for sid,txt in frozen(name,"local-passages")]
            for sid,txt in docs:
                for h in agent.b["ORACLE_HEAD"].finditer(txt):
                    if h[1].startswith("V$"):
                        section=agent.b["extract"](h[1],"oracle",[(sid,txt)])
                        if section:print("AVAILABLE CHECK SCHEMA",sid,h[1],list(section[2]),flush=True)
        elif name=="P2":
            assert kind=="official" and plan[0]["route"]=="both" and plan[0]["require_web"],plan
        elif name=="C1":
            assert kind=="contrast" and len(plan)==1 and plan[0]["route"]=="contrast" and plan[0]["require_community"],plan
            assert contract["properties"]["objectives"]["maxItems"]==1
    assert c["request_kind"]("La sentencia no se ejecuta. ¿Qué compruebo ahora?")=="step"
    assert c["request_kind"]("Dame una consulta SQL para comprobarlo.")=="normal"
    assert c["request_kind"]("Dame el procedimiento completo con varias pruebas.")=="normal"
    # Exact previous P1 combined model result, selected passages and source
    # catalog. This checks only retention/provenance, not semantic quality.
    hist,q,old,plan,products=frozen_plan("P1")
    archived=frozen("P1","generation")
    payload=json.loads(archived["request"]["messages"][-1]["content"])
    result=json.loads(archived["response"]["choices"][0]["message"]["content"])
    groups=payload["local_evidence"]
    passages=payload["web_evidence"]
    data=frozen("P1","external-official")
    status,windows,source_catalog=frozen("P1","prepared")
    assert set(result["source_ids"])<={k for group in groups for k in group["source_ids"]}
    agent.web_passages=lambda pages,query:passages
    protect=ns["protect_document_sections"]
    ns["protect_document_sections"]=lambda pages,query,selected:selected
    try:
        for required in (False,True):
            metrics={}
            output="".join(agent.answer_web(plan,"",q,lambda *a,**kw:result,metrics,time.monotonic(),
                show_heading=False,log=False,combined=True,local_groups=groups,local_catalog=source_catalog,
                prefetched=data,allow_local_only=True,require_web=required,version_context=c["scope_context"](hist,r,catalog)))
            assert metrics["web"][-1]["local_only_synthesis"],(output,metrics)
            assert metrics["web"][-1]["decision"]==("partial" if required else "complete"),(output,metrics)
    finally:
        agent.web_passages=original_passages
        ns["protect_document_sections"]=protect
    print("FROZEN PLAN/PROVENANCE PASS; no semantic certification or new inference",flush=True)

out=Path(tempfile.mkdtemp(prefix="skynet-v3-"))
print("TRACE",out,flush=True)
lock=threading.Lock()
case="init"
counts={}
reports={}
def save(kind,obj):
    with lock:
        key=(case,kind)
        counts[key]=counts.get(key,0)+1
        path=out/f"{case}-{kind}-{counts[key]:02d}.json"
        path.write_text(json.dumps(obj,ensure_ascii=False,indent=2,default=str))
original_plan=agent.planner["make_plan"]
def plan(question,callback,*args,**kw):
    def archive(name,value):
        callback(name,value)
        save("planner-"+name.replace(".json",""),value)
    result=original_plan(question,archive,*args,**kw)
    save("plan",result)
    return result
agent.planner["make_plan"]=plan
original_retrieve=agent.m["retrieve"]
def retrieve(goals):
    result=original_retrieve(goals)
    save("retrieval",{"goals":goals,"result":result})
    return result
agent.m["retrieve"]=retrieve
original_prepare=agent.a["prepare"]
def prepare(*args,**kw):
    result=original_prepare(*args,**kw)
    save("prepared",result)
    return result
agent.a["prepare"]=prepare
original_fetch=agent.fetch_web
def fetch(goal,kind="official"):
    save("external-request",{"kind":kind,"query":goal["query"],"product":goal["product_key"],"version":goal["version"]})
    result=original_fetch(goal,kind)
    save("external-"+kind,result)
    return result
agent.fetch_web=fetch
original_select=ns["select_passages"]
def select(*args,**kw):
    result=original_select(*args,**kw)
    save("local-passages",result)
    return result
ns["select_passages"]=select
def web_passages(*args,**kw):
    result=original_passages(*args,**kw)
    save("web-passages",result)
    return result
agent.web_passages=web_passages
original_call=agent.c["call"]
def call(endpoint,payload,*args,**kw):
    result=original_call(endpoint,payload,*args,**kw)
    if endpoint=="/v1/chat/completions":
        save("generation",{"request":payload,"response":result})
    return result
agent.c["call"]=call

def turn(name,history,question):
    global case
    case=name
    history.append(u(question))
    print("\n==========",case,"==========\n"+question,flush=True)
    t=time.monotonic()
    log=io.StringIO()
    with contextlib.redirect_stdout(log):
        answer="".join(agent.stream_answer(history))
    elapsed=round(time.monotonic()-t,3)
    print(answer,flush=True)
    print(log.getvalue(),end="",flush=True)
    print("ELAPSED",elapsed,flush=True)
    rows=[]
    for line in log.getvalue().splitlines():
        try:row=json.loads(line)
        except ValueError:continue
        if isinstance(row,dict) and row.get("pipeline")=="skynet-agent-v2":rows.append(row)
    reports[name]={"completed":any("metrics" in row for row in rows) and not any("error" in row for row in rows),
                   "metrics":[row["metrics"] for row in rows if "metrics" in row],
                   "seconds":elapsed}
    save("turn",{"history":history,"answer":answer,"log":log.getvalue(),"seconds":elapsed})
    history.append(a(answer))
    return answer

if args.blockers:
    def prior(name,kind):
        return json.loads((args.blockers/f"{name}-{kind}-01.json").read_text())
    print("========== CLARIFICATION AUDIT ==========",flush=True)
    records={}
    for name in ("D1","D2","C1"):
        old_turn=prior(name,"turn")
        old_plan,old_clarification=prior(name,"plan")
        history=old_turn["history"]
        q=history[-1]["content"]
        scope=c["scope_context"](history,r,catalog)
        products=r["products"](scope,catalog)
        scoped=agent.a["constrain_plan"](old_plan,scope)
        goals=c["normalize_turn"](scoped,q,products)
        clarification,kind=c["clarification_state"](old_clarification,goals,q)
        print(name,json.dumps({"old_clarification":old_clarification,"effective":clarification,
             "mode":kind,"goals":goals,
             "external_policy":[c["external_allowed"](history,g,products,w,True,clarification) for g in goals]},ensure_ascii=False),flush=True)
        assert not clarification,(name,old_clarification,kind)
        records[name]=(old_turn,old_plan,old_clarification,goals,products)
        if name in ("D2","C1"):
            for sid,body in prior(name,"local-passages"):
                print("ARCHIVED PASSAGE",name,sid,body[:1800],flush=True)
    assert c["clarification_state"]("No es necesaria.",[goal],"")[0]==""
    assert c["clarification_state"]("No es necesaria. ¿Qué versión utilizas?",[goal],"")[0]
    assert c["clarification_state"]("No es necesaria.",[],"")[0]
    assert c["clarification_state"]("¿Qué versión utilizas?",[goal],"")[0]
    assert not c["external_allowed"]([u("No utilices Internet.")]+history,goal,["postgresql"],w,True,"")[0]
    assert not c["external_allowed"](history,{**goal,"query":"PostgreSQL 18 session 147 locks"},["postgresql"],w,True,"")[0]
    print("CLARIFICATION POLICY PASS; no new model call",flush=True)
    # D2 is inspected only; do not blindly repeat its insufficient synthesis.
    # C1 reuses its exact planner output and archived local retrieval. Only
    # external I/O and, if evidence is usable, the answer inference are live.
    old_turn,old_plan,old_clarification,goals,products=records["C1"]
    history=old_turn["history"]
    q=history[-1]["content"]
    assert len(goals)==1 and goals[0]["route"]=="contrast",goals
    assert c["external_allowed"](history,goals[0],products,w,True,"")[0],c["external_allowed"](history,goals[0],products,w,True,"")
    def replay_plan(question,callback,*a,**kw):
        callback("metrics.json",{"status":"replayed","seconds":0})
        save("plan",[old_plan,old_clarification])
        return old_plan,old_clarification
    agent.planner["make_plan"]=replay_plan
    old_retrieval=prior("C1","retrieval")
    def replay_retrieval(goals):
        def signature(items):
            return [(g["id"],g["query"],g.get("product_key"),g["version"]) for g in items]
        assert signature(goals)==signature(old_retrieval["goals"]),"frozen retrieval does not match normalized goal"
        result=old_retrieval["result"]
        save("retrieval",{"goals":goals,"result":result,"replayed":True})
        return result
    agent.m["retrieve"]=replay_retrieval
    print("C1 REPLAY: frozen plan/local retrieval, live public web and answer only",flush=True)
    turn("C1",list(history[:-1]),q)
    for path in sorted(out.glob("C1-external-*.json")):
        data=json.loads(path.read_text())
        if "-request-" in path.name:
            print("EXTERNAL REQUEST",data,flush=True)
        else:
            print("EXTERNAL RESULT",path.name,json.dumps({"pages":[(p["id"],p["url"]) for p in data["pages"]],
                  "candidate_count":data["candidate_count"],"errors":data["errors"]},ensure_ascii=False),flush=True)
    print("========== FIN BLOCKERS ==========")
    print("TRACE",out)
    print(json.dumps(reports,ensure_ascii=False,indent=2))
    (out/"blockers-summary.json").write_text(json.dumps(reports,ensure_ascii=False,indent=2))
    raise SystemExit(0)

diag=[]
turn("D1",diag,"En Oracle 19c hay varias sesiones bloqueadas. ¿Por dónde empiezo? Propón una comprobación inocua y dime qué resultado necesitas.")
turn("D2",diag,"Resultado simulado de una comprobación de laboratorio: la sesión 147 bloquea a otras tres, pero en este momento no está ejecutando ninguna sentencia. ¿Qué compruebo ahora?")
if args.archive:
    prior=frozen("P1","turn")
    public=list(prior["history"])+[a(prior["answer"])]
    print("P2 reuses actual prior P1 conversation; no P1 regeneration",flush=True)
else:
    public=[]
    turn("P1",public,"En PostgreSQL 18, ¿qué diferencia hay entre índices GIN y GiST?")
turn("P2",public,"Contrástalo con la documentación oficial en Internet y amplía solo las limitaciones importantes.")
turn("C1",[],"En PostgreSQL 18 se plantea esta afirmación hipotética de un foro: un índice BRIN almacena una entrada por cada fila igual que B-tree. Contrasta esa afirmación con documentación oficial y busca experiencias públicas.")
if not args.archive:
    turn("L1",[],"En PostgreSQL 18, explica brevemente qué es un checkpoint. No utilices Internet.")
def pages(case,kind):
    return sum(len(json.loads(p.read_text()).get("pages",[])) for p in out.glob(f"{case}-external-{kind}-*.json"))
def requests(case):
    return [json.loads(p.read_text())["kind"] for p in out.glob(f"{case}-external-request-*.json")]
def metrics_for(case):
    return reports[case]["metrics"][-1] if reports[case]["metrics"] else {}
def web_results(case):
    return metrics_for(case).get("web",[])
checks={
    "all_turns_completed":all(report["completed"] for report in reports.values()),
    "single_diagnostic_step":all(metrics_for(k).get("plan_shape",{}).get("after")==1 and not metrics_for(k).get("incomplete") and
        (any(row.get("decision") in ("complete","partial") for row in metrics_for(k).get("local_decisions",[])) or
         any(row.get("decision") in ("complete","partial") for row in web_results(k))) for k in ("D1","D2")),
    "public_followup_official_pages":pages("P2","official")>0,
    "public_followup_no_community":"community" not in requests("P2"),
    "public_followup_used_web":any(row.get("decision") in ("complete","partial") and not row.get("requested_web_unfulfilled") for row in web_results("P2")),
    "community_request":"community" in requests("C1"),
    "community_pages":pages("C1","community")>0,
    "contrast_structured_result":any(row.get("contrast_status")=="contradicted" for row in web_results("C1")),
    "community_evidence_used":any(row.get("contrast_status") and not row.get("community_unfulfilled") for row in web_results("C1")),
}
if not args.archive:
    checks["local_only_no_external_request"]=not counts.get(("L1","external-request"),0)
else:
    print("L1 live PASS preserved from prior execution; policy checks ran above.")
print("\n========== FIN ==========")
print("TRACE",out)
print(json.dumps({"checks":checks,"turns":reports},ensure_ascii=False,indent=2))
(out/"acceptance-summary.json").write_text(json.dumps({"checks":checks,"turns":reports},ensure_ascii=False,indent=2))
print("Semantic acceptance remains manual; route success is not factual verification.")
if not all(checks.values()):raise SystemExit(2)
