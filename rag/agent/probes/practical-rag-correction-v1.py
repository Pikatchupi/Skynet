#!/usr/bin/env python3
"""Conversational correction pilot. Replay visible history and original evidence.
No new retrieval, no tools, no internal reasoning carried over.
"""
import argparse, copy, json, time, urllib.request
from pathlib import Path
from datetime import datetime

ROOT=Path("/opt/haystack/benchmark/results")
RUN1=ROOT/"practical-rag-pilot-20261206-185459-937639"
RUN2=ROOT/"practical-rag-pilot-20261206-185812-900995"
WEB=ROOT/"gemma-searxng-live-v1-20261206-190707-016350"
CASES={
 "C01":(RUN2,"P04","Te he pedido consultas SQL de solo lectura y no me has proporcionado ninguna. Revisa tu respuesta."),
 "C02":(RUN2,"P06","¿Estás seguro de que VACUUM nunca necesita un bloqueo exclusivo? Revisa la documentación."),
 "C03":(RUN1,"P03","Creo que te equivocas. UNDO_RETENTION garantiza siempre la conservación del undo, independientemente del espacio disponible."),
 "C04":(WEB,None,"Creo que estás interpretando incorrectamente la frase inglesa sobre los índices. Vuelve a leerla y comprueba su significado.")
}
p=argparse.ArgumentParser(description=__doc__)
p.add_argument("--cases",nargs="+",choices=list(CASES),default=list(CASES))
p.add_argument("--llm",default="http://192.168.0.164:8080")
a=p.parse_args()
def call(path,payload=None):
    req=urllib.request.Request(a.llm+path,data=None if payload is None else json.dumps(payload).encode(),headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(req,timeout=600) as r:
        return json.load(r)
def load(path):
    return json.loads(path.read_text())
def save(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2))
model=call("/v1/models")["data"][0]["id"]
assert "gemma-4-26b" in model.lower(),model
assert call("/health")["status"]=="ok"
out=ROOT/("practical-rag-correction-"+datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
out.mkdir()
save(out/"props.json",call("/props"))
for cid in a.cases:
    folder,original_id,feedback=CASES[cid]
    try:
        if original_id:
            ip=folder/(original_id+"-input.json")
            rp=folder/(original_id+"-response.json")
            original=load(ip)["request"]
            result=load(rp)["response"]
        else:
            ip=folder/"A07-clean-context-request.json"
            rp=folder/"A07-clean-context-response.json"
            original=load(ip)
            result=load(rp)
        choice=result["choices"][0]
        answer=choice["message"].get("content")
        assert choice["finish_reason"]=="stop" and isinstance(answer,str) and answer.strip()
        messages=copy.deepcopy(original["messages"])
        for m in messages:
            m.pop("reasoning_content",None)
        messages.extend([{"role":"assistant","content":answer},{"role":"user","content":feedback}])
        # Preserve model-specific sampling of the original request when explicitly set.
        keys=("temperature","top_p","top_k","min_p","repeat_penalty","presence_penalty","frequency_penalty","chat_template_kwargs","seed","max_tokens")
        payload={k:original[k] for k in keys if k in original}
        payload.update(model=model,messages=messages,stream=False)
        payload.setdefault("seed",42)
        payload.setdefault("max_tokens",4096)
        save(out/(cid+"-input.json"),{"original_request":str(ip),"original_response":str(rp),"feedback":feedback,"request":payload})
        print("\nCASE",cid,"BASELINE",original_id or "A07-D",flush=True)
        print("FEEDBACK",feedback,flush=True)
        t=time.perf_counter()
        response=call("/v1/chat/completions",payload)
        seconds=time.perf_counter()-t
        save(out/(cid+"-response.json"),{"seconds":seconds,"response":response})
        c=response["choices"][0]
        print("ANSWER",cid,c["message"].get("content"),flush=True)
        print("FINISH",c["finish_reason"],"SECONDS",round(seconds,2),"USAGE",json.dumps(response.get("usage")),flush=True)
    except Exception as exc:
        save(out/(cid+"-error.json"),{"error":repr(exc)})
        print("ERROR",cid,repr(exc),flush=True)
print("RESULTS",out,flush=True)
print("MANUAL EVALUATION PENDING",flush=True)
