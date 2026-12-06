#!/usr/bin/env python3
"""Bounded question decomposition pilot, local read-only retrieval.
Architecture: independent subquestion evidence, one final synthesis.
No new services, no index writes, no changes to deployed Hayhooks.
"""
import argparse,json,os,re,runpy,time,urllib.request
from pathlib import Path
from haystack.dataclasses import ChatMessage
from haystack.components.generators.chat import OpenAIChatGenerator
from haystack.components.joiners import DocumentJoiner
from haystack.utils import Secret

CASES={
"QD01":"En Oracle 19c aparece ORA-01552 al intentar utilizar el segmento rollback SYSTEM para SYSAUDIT. Explica las posibles causas y proporciona consultas SQL de solo lectura para diagnosticarlo, verificando vistas y columnas.",
"QD02":"En Oracle 19c, explica la diferencia entre UNDO_RETENTION y RETENTION GUARANTEE, el efecto de AUTOEXTEND y qué sucede cuando falta espacio.",
"QD03":"En PostgreSQL 18.7, compara VACUUM y VACUUM FULL: recuperación de espacio, bloqueos (incluidas excepciones), y cuándo utilizar cada uno.",
"QD04":"En Solaris 11.3, explica cómo diagnosticar un servicio SMF en maintenance. Proporciona comandos de solo lectura para identificar el estado, dependencias y logs, sin reiniciar ni modificar el servicio.",
"QD05":"En Oracle 19c, indica la causa y acción oficial del código de prueba ORA-99999. Si no encuentras evidencia, no inventes una respuesta."
}
p=argparse.ArgumentParser()
p.add_argument("--cases",nargs="+",choices=list(CASES),default=list(CASES))
a=p.parse_args()
core=runpy.run_path(str(Path(__file__).resolve().parents[1]/"skynet-tecnico"/"pipeline_wrapper.py"))
with urllib.request.urlopen(core["LLM"]+"/v1/models",timeout=10) as r:
    model=json.load(r)["data"][0]["id"]
assert "gemma-4-26b" in model.lower()
def generator(limit,structured=False):
    kw={"max_tokens":limit,"seed":42}
    if structured: kw["response_format"]={"type":"json_object"}
    return OpenAIChatGenerator(api_key=Secret.from_token("skynet-local"),model=model,api_base_url=core["LLM"]+"/v1",timeout=600,max_retries=0,generation_kwargs=kw)
planner=generator(1536,True)
answerer=generator(4096)
PLAN="""You are a technical documentation search planner. Decompose the user's question into 1 to 4 distinct information needs, not paraphrases. Return only JSON {"needs":[{"need":"what must be established","query":"short English technical documentation search"}]}. Preserve the exact product/version and relevant user-provided technical identifiers. Exact error codes are searched separately: do not repeat them in unrelated configuration or diagnostic searches. For SQL or command diagnostics, include a distinct search for official reference definitions, syntax, views and columns where relevant. Do not invent exact identifiers; use descriptive terms if uncertain. No answers, no hypothetical documents."""
os.umask(0o077)
dest=Path("/opt/haystack/benchmark/results")/("query-decomposition-v1-"+time.strftime("%Y%m%d-%H%M%S"))
dest.mkdir(parents=True,exist_ok=False)
for case in a.cases:
    q=CASES[case]
    chosen=core["scope"]([{"role":"user","content":q}])
    assert chosen,case
    product,version=chosen
    filt={"operator":"AND","conditions":[{"field":"meta.product","operator":"==","value":product},{"field":"meta.version","operator":"==","value":version}]}
    anchors=list(dict.fromkeys(x.upper() for x in core["ANCHOR"].findall(q)))[:3]
    protected=[]
    missing=[]
    started=time.perf_counter()
    for anchor in anchors:
        pattern=re.compile(r"(?<![\w$])"+re.escape(anchor)+r"(?![\w$])",re.I)
        hits=[d for d in core["bm"].run(query=anchor,filters=filt)["documents"] if pattern.search(d.content or "")][:1]
        if not hits: missing.append(anchor)
        protected.extend(hits)
    result=dict(case=case,question=q,scope=chosen,anchors=anchors,missing=missing,planning_seconds=0,generation_seconds=0)
    print("\n====",case,"====",q,flush=True)
    if any(x.startswith("ORA-") for x in missing):
        result.update(status="abstained",answer="No he recuperado evidencia del código solicitado en la documentación seleccionada. Esto no demuestra su ausencia en todo el corpus.",total_seconds=round(time.perf_counter()-started,3))
        (dest/(case+".json")).write_text(json.dumps(result,ensure_ascii=False,indent=2))
        print(result["answer"],flush=True)
        continue
    t=time.perf_counter()
    reply=planner.run(messages=[ChatMessage.from_system(PLAN),ChatMessage.from_user(q)])["replies"][0]
    result["planning_seconds"]=round(time.perf_counter()-t,3)
    result["planner_meta"]=reply.meta
    result["planner_raw"]=reply.text
    try:
        plan=json.loads(reply.text)["needs"]
        assert isinstance(plan,list) and 1<=len(plan)<=4
        assert all(isinstance(n,dict) and isinstance(n.get("need"),str) and n["need"].strip() and isinstance(n.get("query"),str) and 0<len(n["query"].strip())<=500 for n in plan)
        assert len({n["query"].strip().casefold() for n in plan})==len(plan)
    except (ValueError,TypeError,KeyError,AssertionError) as e:
        result.update(status="invalid_plan",error=str(e))
        (dest/(case+".json")).write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str))
        print("INVALID PLAN",reply.text,flush=True)
        continue
    result["plan"]=plan
    print("PLAN",json.dumps(plan,ensure_ascii=False),"SECONDS",result["planning_seconds"],flush=True)
    t=time.perf_counter()
    pools=[]
    for n in plan:
        query=n["query"]
        b=core["bm"].run(query=query,filters=filt,top_k=10)["documents"]
        v=core["vec"].run(query_embedding=core["emb"].run(text=query)["embedding"],filters=filt,top_k=10)["documents"]
        # Native RRF within each need only, never across needs.
        ranked=DocumentJoiner(join_mode="reciprocal_rank_fusion",top_k=10).run(documents=[b,v])["documents"]
        pools.append(ranked)
    contexts=[]
    seen={}
    words=0
    selections=[[] for n in plan]
    def add(d,need):
        global words
        assert d.meta.get("product")==product and d.meta.get("version")==version
        txt="\n".join(core["win"].run(retrieved_documents=[d],window_size=1)["context_windows"])
        key=(d.meta.get("file_name"),txt)
        if key in seen:
            row=seen[key]
            if need not in row["needs"]: row["needs"].append(need)
            return row["label"]
        count=len(txt.split())
        if not count or words+count>6000: return None
        row=dict(label="D"+str(len(contexts)+1),id=d.id,file=d.meta.get("file_name"),page=d.meta.get("page_number"),text=txt,needs=[need])
        seen[key]=row
        contexts.append(row)
        words+=count
        return row["label"]
    for d in protected: add(d,"Identificador literal")
    # Round-robin: one source per need before a second source.
    # Shared evidence is stored once and linked to each applicable need.
    for round_no in range(2):
        for i,ranked in enumerate(pools):
            for d in ranked:
                label=add(d,plan[i]["need"])
                if label and label not in selections[i]:
                    selections[i].append(label)
                    break
    result.update(contexts=contexts,selections=selections,words=words,retrieval_seconds=round(time.perf_counter()-t,3),candidate_ids=[[d.id for d in pool] for pool in pools])
    print("CONTEXTS",len(contexts),"WORDS",words,"RETRIEVAL_SECONDS",result["retrieval_seconds"],flush=True)
    for n,labels in zip(plan,selections): print("NEED",n["need"],"SOURCES",labels,flush=True)
    for c in contexts: print(c["label"],c["file"],c["page"],flush=True)
    (dest/(case+"-request.json")).write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str))
    if not contexts:
        result.update(status="no_context",answer="No he recuperado evidencia suficiente.")
    else:
        source="\n\n".join(f"[{c['label']}] Archivo: {c['file']}; página física del ancla: {c['page']}; necesidades: {', '.join(c['needs'])}.\n{c['text']}" for c in contexts)
        coverage=json.dumps([dict(need=n["need"],sources=labels) for n,labels in zip(plan,selections)],ensure_ascii=False)
        msg=q+"\n\nMAPA DE BÚSQUEDAS (no constituye evidencia):\n"+coverage+"\n\nDOCUMENTACIÓN RECUPERADA:\n"+source
        t=time.perf_counter()
        reply=answerer.run(messages=[ChatMessage.from_system(core["SYSTEM"]),ChatMessage.from_user(msg)])["replies"][0]
        result.update(status="generated",answer=reply.text,meta=reply.meta,generation_seconds=round(time.perf_counter()-t,3))
    result["total_seconds"]=round(time.perf_counter()-started,3)
    (dest/(case+".json")).write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str))
    print("===== ANSWER",case,"=====",flush=True)
    print(result["answer"],flush=True)
    print("TIMINGS",result["planning_seconds"],result["retrieval_seconds"],result["generation_seconds"],result["total_seconds"],"META",json.dumps(result.get("meta",{}),default=str),flush=True)
print("LOCAL EVIDENCE:",dest,flush=True)
