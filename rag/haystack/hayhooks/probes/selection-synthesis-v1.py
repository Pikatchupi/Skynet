#!/usr/bin/env python3
"""Compare answer generation on three saved evidence selections.
No retrieval, expansion, reranking, or index writes. Same Gemma and system prompt.
"""
import argparse,json,os,runpy,time,urllib.request
from pathlib import Path
from haystack.dataclasses import ChatMessage
from haystack.components.generators.chat import OpenAIChatGenerator
from haystack.utils import Secret

p=argparse.ArgumentParser()
p.add_argument("diversity",type=Path)
p.add_argument("pyversity",type=Path)
p.add_argument("--cases",nargs="+",choices=["RRF","DIVERSITY","GTE_DPP"],default=["DIVERSITY","RRF","GTE_DPP"])
a=p.parse_args()
div=json.loads(a.diversity.read_text())
pyv=json.loads(a.pyversity.read_text())
def one(items, predicate):
    matches=[r for r in items if predicate(r)]
    assert len(matches)==1, "Expected exactly one saved selection"
    return matches[0]["contexts"]
cases={
    "RRF":one(div["results"],lambda r:r["name"]=="GLOBAL_reciprocal_rank_fusion"),
    "DIVERSITY":one(div["results"],lambda r:r["name"]=="EACH_RETRIEVER_PER_QUERY_2"),
    "GTE_DPP":one(pyv["results"],lambda r:r["score"]=="GTE" and r["strategy"]=="DPP" and r["diversity"]==0.7),
}
# Read the exact deployed prompt without importing a live document store.
import ast
wrapper=Path(__file__).resolve().parents[1]/"skynet-tecnico"/"pipeline_wrapper.py"
constants={}
for node in ast.parse(wrapper.read_text()).body:
    if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name) and node.targets[0].id in ("SYSTEM","LLM"):
        constants[node.targets[0].id]=ast.literal_eval(node.value)
assert set(constants)=={"SYSTEM","LLM"}
with urllib.request.urlopen(constants["LLM"]+"/v1/models",timeout=10) as r:
    model=json.load(r)["data"][0]["id"]
assert "gemma-4-26b" in model.lower()
generator=OpenAIChatGenerator(api_key=Secret.from_token("skynet-local"),model=model,api_base_url=constants["LLM"]+"/v1",timeout=600,max_retries=0,generation_kwargs={"max_tokens":4096,"seed":42})
# Same explicit standalone task for each selection; not a replay of the exact prior conversation.
q="En Oracle Database 19c aparece ORA-01552 al intentar utilizar el segmento de rollback SYSTEM para el tablespace SYSAUDIT. Explica las posibles causas y proporciona consultas SQL de solo lectura para diagnosticar el problema. Verifica las vistas y sus columnas con la documentación recuperada. No propongas modificaciones ni inventes datos."
os.umask(0o077)
dest=Path("/opt/haystack/benchmark/results")/("tei-selection-synthesis-"+time.strftime("%Y%m%d-%H%M%S"))
dest.mkdir(parents=True,exist_ok=False)
for name in a.cases:
    rows=cases[name]
    source="\n\n".join(f"[D{i}] Archivo: {r['file']}; página física del ancla: {r['page']}.\n{r['text']}" for i,r in enumerate(rows,1))
    messages=[ChatMessage.from_system(constants["SYSTEM"]),ChatMessage.from_user(q+"\n\nDOCUMENTACIÓN RECUPERADA:\n"+source)]
    request=dict(model=model,system=constants["SYSTEM"],question=q,contexts=rows,max_tokens=4096,seed=42)
    (dest/(name+"-request.json")).write_text(json.dumps(request,ensure_ascii=False,indent=2))
    print("GENERATING",name,"DOCS",len(rows),"WORDS",sum(len(r["text"].split()) for r in rows),flush=True)
    t=time.perf_counter()
    reply=generator.run(messages=messages)["replies"][0]
    elapsed=round(time.perf_counter()-t,3)
    result=dict(case=name,seconds=elapsed,answer=reply.text,meta=reply.meta)
    (dest/(name+"-response.json")).write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str))
    print("===== ANSWER",name,"=====",flush=True)
    print(reply.text,flush=True)
    print("SECONDS",elapsed,"META",json.dumps(reply.meta,ensure_ascii=False,default=str),flush=True)
print("LOCAL EVIDENCE:",dest)
