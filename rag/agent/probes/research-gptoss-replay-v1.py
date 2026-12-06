#!/usr/bin/env python3
"""A07-G: replay exact audit/synthesis messages with validated GPT-OSS request profile."""
import argparse,json,time,urllib.request
from pathlib import Path
from datetime import datetime
p=argparse.ArgumentParser()
p.add_argument("--case",choices=["audit","synthesis"],default="audit")
p.add_argument("--llm",default="http://192.168.0.164:18080")
p.add_argument("--root",type=Path,default=Path("/opt/haystack/benchmark/results/gemma-searxng-live-v1-20261206-190707-016350"))
a=p.parse_args()
def call(path,payload=None):
    req=urllib.request.Request(a.llm+path,data=None if payload is None else json.dumps(payload).encode(),headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(req,timeout=600) as r:
        return json.load(r)
model=call("/v1/models")["data"][0]["id"]
assert "gpt-oss-20b" in model.lower(),model
assert call("/health")["status"]=="ok"
folder={"audit":"A07-E-audit-20261206-192435-956925","synthesis":"A08-A-synthesis-20261206-193506-599915"}[a.case]
original=json.loads((a.root/folder/"request.json").read_text())
payload={"model":model,"messages":original["messages"],"seed":original["seed"],"max_tokens":original["max_tokens"],"stream":False,
"temperature":0.3,"top_p":1,"top_k":0,"repeat_penalty":1,"presence_penalty":0,"min_p":0,"frequency_penalty":0,"reasoning_effort":"high"}
out=a.root/("A07-G-gptoss-"+a.case+"-"+datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
out.mkdir()
(out/"request.json").write_text(json.dumps(payload,ensure_ascii=False,indent=2))
(out/"props.json").write_text(json.dumps(call("/props"),indent=2))
print("CASE",a.case,"MODEL",model,"SEED",payload["seed"],"MAX_TOKENS",payload["max_tokens"],flush=True)
t=time.perf_counter()
r=call("/v1/chat/completions",payload)
elapsed=time.perf_counter()-t
(out/"response.json").write_text(json.dumps(r,ensure_ascii=False,indent=2))
c=r["choices"][0]
print(c["message"].get("content"))
print("FINISH",c["finish_reason"],"SECONDS",round(elapsed,2),"USAGE",json.dumps(r.get("usage")),"TIMINGS",json.dumps(r.get("timings")))
print("RESULTS",out)
print("MANUAL EVALUATION PENDING")
