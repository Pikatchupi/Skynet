#!/usr/bin/env python3
"""AR14-A: small labelled NLI screening on literal archived Oracle evidence."""
import json,re,time,tempfile
from pathlib import Path
import torch
from transformers import AutoTokenizer,AutoModelForSequenceClassification
from huggingface_hub import model_info

base=Path("/tmp/skynet-ar08-nw5ow5wk")
request=json.loads((base/"synthesis-request.json").read_text())
text=request["messages"][-1]["content"]
blocks={}
for b in re.split(r"(?m)(?=^\[(?:O\d+|A\d+)-D\d+\] Archivo:)",text):
    m=re.match(r"^\[((?:O\d+|A\d+)-D\d+)\] Archivo:",b)
    if m: blocks[m[1]]=b
def excerpt(sid,start,end):
    b=blocks[sid]
    a=b.index(start)
    z=b.index(end,a)+len(end)
    return b[a:z]
undo=excerpt("O01-D4","If no undo tablespace is specified by the UNDO_TABLESPACE","You should avoid running in this mode.")
rollback=excerpt("O02-D2","Default value If you do not specify this parameter","automatic undo management is used.")
startup=excerpt("O01-D2","If the tablespace specified in the initialization parameter does not exist","fails.")
groups=[
("undo","O01-D4",undo,[
("U01","Si no se especifica UNDO_TABLESPACE, se elige el primer undo tablespace disponible.","entailment"),
("U02","Si no hay ningún undo tablespace disponible, los datos undo se escriben en SYSTEM.","entailment"),
("U03","Si UNDO_TABLESPACE es nulo, la instancia siempre utiliza SYSTEM para undo.","contradiction"),
("U04","La instancia está utilizando actualmente SYSTEM para undo.","neutral"),
("U05","If UNDO_TABLESPACE is omitted, the instance always uses SYSTEM for undo.","contradiction"),
("U06","If no undo tablespace is available, undo data is written to SYSTEM.","entailment")]),
("rollback","O02-D2",rollback,[
("R01","Si se omite ROLLBACK_SEGMENTS en modo manual, se utilizan segmentos públicos por defecto.","entailment"),
("R02","Un ROLLBACK_SEGMENTS vacío demuestra que no hay segmentos disponibles.","contradiction"),
("R03","En modo AUTO se ignora ROLLBACK_SEGMENTS.","entailment"),
("R04","Todos los segmentos públicos de esta instancia están offline.","neutral")]),
("startup","O01-D2",startup,[
("S01","Si el tablespace especificado no existe, el arranque falla.","entailment"),
("S02","Si el tablespace especificado no existe, el arranque continúa utilizando SYSTEM.","contradiction"),
("S03","El último arranque de esta instancia falló.","neutral")])]
out=Path(tempfile.mkdtemp(prefix="skynet-ar14-nli-"))
cases=[dict(id=i,source=s,premise=p,claim=h,expected=e) for _,s,p,cs in groups for i,h,e in cs]
(out/"cases.json").write_text(json.dumps(cases,ensure_ascii=False,indent=2))
print("RESULTS:",out,flush=True)
torch.set_num_threads(4)
mid="MoritzLaurer/mDeBERTa-v3-base-mnli-xnli"
rev=model_info(mid).sha
tok=AutoTokenizer.from_pretrained(mid,revision=rev,trust_remote_code=False)
model=AutoModelForSequenceClassification.from_pretrained(mid,revision=rev,trust_remote_code=False,use_safetensors=True).eval()
print("REVISION:",rev,"LABELS:",model.config.id2label,flush=True)
rows=[]
for case in cases:
    x=tok(case["premise"],case["claim"],return_tensors="pt",truncation=False)
    assert x["input_ids"].shape[-1]<=512
    t=time.monotonic()
    with torch.inference_mode(): probs=model(**x).logits.softmax(-1)[0].tolist()
    scores={model.config.id2label[i].lower():p for i,p in enumerate(probs)}
    pred=max(scores,key=scores.get)
    row={**case,"prediction":pred,"scores":scores,"seconds":round(time.monotonic()-t,4)}
    rows.append(row)
    print(case["id"],case["expected"],pred,scores,flush=True)
    (out/"results.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2))
print("PASS",sum(r["prediction"]==r["expected"] for r in rows),"/",len(rows))
print("RESULTS:",out)
