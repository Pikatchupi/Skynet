#!/usr/bin/env python3
"""Frozen evidence comparison. No retrieval or planning. Local endpoints only."""
import argparse, ast, json, os, re, time, urllib.request, hashlib
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument("--model",required=True,choices=["gemma","gptoss"])
p.add_argument("--cases",nargs="+",choices=["O01","O02","O03","O04","O05","O06"],default=["O01","O02","O03","O04","O05","O06"])
a=p.parse_args()
root=Path(__file__).resolve().parents[1]
ev=root/"evidence/20261206-qd-v1"
def load(n):
    return {c["label"]:c for c in json.loads((ev/f"QD0{n}-request.json").read_text())["contexts"]}
oracle,undo,pg,smf=[load(n) for n in range(1,5)]
def excerpt(row, start, end=None):
    s=row["text"]
    i=s.index(start)
    j=s.index(end,i) if end else len(s)
    return dict(file=row["file"],page=row["page"],text=s[i:j])
def full(row): return {k:row[k] for k in ("file","page","text")}
cases={
"O01":("Oracle 19c: explica causa y acción oficial de ORA-01552, distinguiendo clon/TSPITR y base normal. No ejecutes cambios.",[excerpt(oracle["D1"],"ORA-01552:","ORA-01553:")]),
"O02":("Oracle 19c: construye exclusivamente una consulta SQL de solo lectura para obtener la retención de undo ajustada. Indica qué otra información falta para consultar el estado de segmentos de rollback.",[full(oracle["D5"])]),
"O03":("Oracle 19c: ¿puedo asegurar que UNDO_RETENTION siempre se respeta aunque falte espacio? Explica el cambio de RU 19.7 y qué no se puede concluir sobre RETENTION GUARANTEE con estas evidencias.",[full(undo["D1"])]),
"O04":("PostgreSQL 18.7: compara VACUUM y VACUUM FULL en espacio, bloqueos y excepciones. ¿VACUUM sin ANALYZE actualiza las estadísticas del optimizador como ANALYZE?",[full(pg["D1"]),full(pg["D2"])]),
"O05":("Solaris 11.3: distingue dependencias y dependientes de un servicio SMF, explica qué muestra svcs -D, cómo consultar dependencias y ver logs sin modificar nada.",[full(smf["D1"]),full(smf["D2"]),full(smf["D4"])]),
"O06":("Oracle 19c: ¿está documentada la vista V$ROLLBACK_SEGMENT en los fragmentos? ¿Puedes confirmar sus columnas y construir una consulta sobre ella?",[excerpt(oracle["D1"],"ORA-01552:","ORA-01553:"),full(oracle["D3"])])
}
system=next(ast.literal_eval(n.value) for n in ast.parse((root/"skynet-tecnico/pipeline_wrapper.py").read_text()).body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=="SYSTEM")
url="http://192.168.0.164:"+("8080" if a.model=="gemma" else "18080")
def call(path,payload=None):
    req=urllib.request.Request(url+path,data=None if payload is None else json.dumps(payload).encode(),headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(req,timeout=600) as r: return json.load(r)
model=call("/v1/models")["data"][0]["id"]
assert ("gemma-4-26b" if a.model=="gemma" else "gpt-oss-20b") in model.lower(),model
assert call("/health")["status"]=="ok"
os.umask(0o077)
dest=Path("/opt/haystack/benchmark/results")/("frozen-evidence-v1-"+a.model+"-"+time.strftime("%Y%m%d-%H%M%S"))
dest.mkdir(parents=True,exist_ok=False)
(dest/"props.json").write_text(json.dumps(call("/props"),indent=2))
for case in a.cases:
    question,rows=cases[case]
    source="\n\n".join(f"[D{i}] Archivo: {r['file']}; página física del ancla: {r['page']}.\n{r['text']}" for i,r in enumerate(rows,1))
    messages=[{"role":"system","content":system},{"role":"user","content":question+"\n\nDOCUMENTACIÓN RECUPERADA:\n"+source}]
    digest=hashlib.sha256(json.dumps(messages,ensure_ascii=False,sort_keys=True).encode()).hexdigest()
    payload=dict(model=model,messages=messages,seed=42,max_tokens=4096,stream=False)
    if a.model=="gptoss": payload.update(temperature=.3,top_p=1,top_k=0,min_p=0,repeat_penalty=1,presence_penalty=0,frequency_penalty=0,reasoning_effort="high")
    else: payload.update(temperature=1,top_p=.95,top_k=64,min_p=0)
    (dest/(case+"-request.json")).write_text(json.dumps(payload,ensure_ascii=False,indent=2))
    print("CASE",case,"EVIDENCE_SHA256",digest,"WORDS",sum(len(r["text"].split()) for r in rows),flush=True)
    t=time.perf_counter()
    response=call("/v1/chat/completions",payload)
    elapsed=round(time.perf_counter()-t,3)
    (dest/(case+"-response.json")).write_text(json.dumps(response,ensure_ascii=False,indent=2))
    c=response["choices"][0]
    print(c["message"].get("content"),flush=True)
    print("FINISH",c["finish_reason"],"SECONDS",elapsed,"USAGE",json.dumps(response.get("usage")),flush=True)
    (dest/(case+"-metrics.json")).write_text(json.dumps(dict(case=case,evidence_sha256=digest,seconds=elapsed,finish=c["finish_reason"],usage=response.get("usage")),indent=2))
print("LOCAL EVIDENCE:",dest)
