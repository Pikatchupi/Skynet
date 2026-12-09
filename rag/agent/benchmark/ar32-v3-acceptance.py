#!/usr/bin/env python3
"""Integrated V3 candidate acceptance, isolated; no DB commands or deployment."""
import contextlib
import io
import json
import runpy
import tempfile
import threading
import time
from pathlib import Path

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
agent.web_passages=original_passages
print("CONTRAST STRUCTURAL GATE PASS (synthetic; not semantic validation)",flush=True)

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

diag=[]
turn("D1",diag,"En Oracle 19c hay varias sesiones bloqueadas. ¿Por dónde empiezo? Propón una comprobación inocua y dime qué resultado necesitas.")
turn("D2",diag,"Resultado simulado de una comprobación de laboratorio: la sesión 147 bloquea a otras tres, pero en este momento no está ejecutando ninguna sentencia. ¿Qué compruebo ahora?")
public=[]
turn("P1",public,"En PostgreSQL 18, ¿qué diferencia hay entre índices GIN y GiST?")
turn("P2",public,"Contrástalo con la documentación oficial en Internet y amplía solo las limitaciones importantes.")
turn("C1",[],"En PostgreSQL 18 se plantea esta afirmación hipotética de un foro: un índice BRIN almacena una entrada por cada fila igual que B-tree. Contrasta esa afirmación con documentación oficial y busca experiencias públicas.")
turn("L1",[],"En PostgreSQL 18, explica brevemente qué es un checkpoint. No utilices Internet.")
def pages(case,kind):
    return sum(len(json.loads(p.read_text()).get("pages",[])) for p in out.glob(f"{case}-external-{kind}-*.json"))
checks={
    "all_turns_completed":all(report["completed"] for report in reports.values()),
    "public_followup_official_pages":pages("P2","official")>0,
    "community_pages":pages("C1","community")>0,
    "contrast_structured_result":any("contrast_status" in row for m in reports["C1"]["metrics"] for row in m.get("web",[])),
    "local_only_no_external_request":not counts.get(("L1","external-request"),0),
}
print("\n========== FIN ==========")
print("TRACE",out)
print(json.dumps({"checks":checks,"turns":reports},ensure_ascii=False,indent=2))
(out/"acceptance-summary.json").write_text(json.dumps({"checks":checks,"turns":reports},ensure_ascii=False,indent=2))
print("Semantic acceptance remains manual; route success is not factual verification.")
if not all(checks.values()):raise SystemExit(2)
