#!/usr/bin/env python3
"""AR26-A: deterministic assembly of validated component archives.
Offline replay only. No inference, network calls, database execution or service changes.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
from datetime import datetime, timezone

def load(path):
    return json.loads(path.read_text())
def save(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--research",type=Path,default=Path("/tmp/skynet-ar09-8rgos0nv"))
    p.add_argument("--functional",type=Path,default=Path("/tmp/skynet-ar18-jrssh6bs"))
    p.add_argument("--sql",type=Path,default=Path("/tmp/skynet-ar24-c-8s_ks_4e"))
    p.add_argument("--catalog",type=Path,default=Path("/tmp/skynet-ar08-nw5ow5wk/catalog.json"))
    p.add_argument("--passages",type=Path,default=Path("/tmp/skynet-ar17-thd28q3j/results.json"))
    p.add_argument("--schema",type=Path,default=Path("/tmp/skynet-ar21-soss9ukw/results.json"))
    p.add_argument("--batch",type=Path,default=Path("/tmp/skynet-ar25-kcc9j0tg/results.json"))
    p.add_argument("--output",type=Path,default=Path("/opt/skynet-ar26"))
    a=p.parse_args()
    os.umask(0o077)
    out=a.output/datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    out.mkdir(parents=True,exist_ok=False)
    manifest={}
    def read(path):
        data=path.read_bytes()
        manifest[str(path)]={"sha256":hashlib.sha256(data).hexdigest()}
        return json.loads(data)
    def answer(path):
        r=read(path)
        c=r["choices"][0]
        if c["finish_reason"]!="stop" or not c["message"]["content"].strip():
            raise ValueError(f"Incomplete archived response: {path}")
        return c["message"]["content"],r.get("usage")
    research,_=answer(a.research/"D-response.json")
    plan=json.loads(research)
    catalog=read(a.catalog)
    passages=read(a.passages)
    blocks=[]
    for name,case in (("A","U01"),("B","R01"),("C","S01")):
        req=read(a.functional/f"{name}-request.json")
        text,usage=answer(a.functional/f"{name}-response.json")
        row=next(r for r in passages if r["profile"]=="L24" and r["case"]==case)
        supplied=req["messages"][-1]["content"]
        hits=row["hits"][:3]
        refs=[]
        for hit in hits:
            if hit["text"] not in supplied:
                raise ValueError("Archived functional evidence differs from ranked passage")
            sid=hit["source"]
            if sid not in catalog: raise ValueError("Unknown source")
            refs.append({"id":sid,"file":hit["file"],"pages":hit["pages"]})
        blocks.append({"kind":"functional","case":case,"text":text,"sources":refs,"usage":usage,
                       "status":"previously_reviewed_directed_control"})
    schema_archive=read(a.schema)
    # AR21 raw schema evidence is preserved as an archive; do not infer its
    # container structure or invent page references from an SQL response.
    for name,view in (("A","V$PARAMETER"),("B","V$ROLLSTAT")):
        req=read(a.sql/f"{name}-request.json")
        text,usage=answer(a.sql/f"{name}-response.json")
        intent=json.loads(text)
        if intent["view"]!=view: raise ValueError("Unexpected view")
        path=a.sql/f"{name}.sql"
        data=path.read_bytes()
        manifest[str(path)]={"sha256":hashlib.sha256(data).hexdigest()}
        blocks.append({"kind":"sql","view":view,"intent":intent,"sql":data.decode(),
                       "schema_evidence":req["messages"][-1]["content"],"usage":usage,
                       "status":"previously_validated_directed_control"})
    for row in read(a.batch):
        if row["id"]=="O01" and row["grade"]=="PASS":
            blocks.append({"kind":"sql","view":row["view"],"intent":row["intent"],
                           "sql":row["sql"],"sources":[row["source"]],"usage":row["usage"],
                           "status":"previously_validated_directed_control"})
    save(out/"manifest.json",manifest)
    save(out/"research-plan.json",plan)
    save(out/"blocks.json",blocks)
    save(out/"schema-archive.json",schema_archive)
    lines=["# AR26-A — Diagnóstico compuesto (replay supervisado)",
           "No se ha consultado una base de datos. No hay causa raíz confirmada.",
           "Los bloques son resultados archivados de controles dirigidos; no una nueva respuesta autónoma.",
           "## Evidencia funcional"]
    for b in blocks:
        if b["kind"]!="functional":continue
        lines.extend(["",b["text"],"","Ventanas documentales suministradas (no citas por afirmación):"])
        for s in {x["id"]:x for x in b["sources"]}.values():
            lines.append(f"- {s['id']}: {s['file']}, páginas físicas {s['pages']}")
    lines.append("\n## Consultas de solo lectura propuestas")
    for b in blocks:
        if b["kind"]!="sql":continue
        lines.extend(["",f"### {b['view']}","", "~~~sql",b["sql"].rstrip(),"~~~"])
        for s in b.get("sources",[]):
            lines.append(f"Fuente: {s['file']}, páginas físicas {s['pages']}")
        if "schema_evidence" in b:
            lines.append("Definición suministrada al generador conservada en blocks.json; atribución exacta pendiente.")
    lines.extend(["","## Limitaciones","No se han ejecutado las consultas. La configuración de parámetros no demuestra el estado operativo. No se ha establecido que la base sea un clon. No se ha comprobado el resultado real de ninguna consulta."])
    report="\n".join(lines)+"\n"
    (out/"diagnosis.md").write_text(report)
    print(report,flush=True)
    print("BLOCKS:",len(blocks),"RESULTS:",out,flush=True)
if __name__=="__main__":
    main()
