#!/usr/bin/env python3
"""AR26-B: live integrated diagnostic candidate. Directed plan, no answer oracle.
Native MCP retrieval, local passage ranking, scoped generation, bounded SQL AST.
No database execution, no production deployment. Durable private traces.
"""
import argparse
import json
import os
import re
import runpy
import subprocess
from pathlib import Path
from datetime import datetime, timezone
from time import monotonic
from urllib.request import urlopen
from jsonschema import validate
from haystack import Document
from haystack.components.preprocessors import DocumentSplitter
from haystack.components.retrievers.in_memory import InMemoryBM25Retriever
from haystack.document_stores.in_memory import InMemoryDocumentStore

ROOT=Path(__file__).resolve().parent
B=runpy.run_path(str(ROOT/"ar25-batch.py"))
M=B["M"]
C=M["CONTROLS"]
R=runpy.run_path(str(ROOT.parent/"skynet-agent-v1/search_knowledge/pipeline_wrapper.py"))
MODEL=M["MODEL"]
# First integration control; neither an autonomous plan nor a holdout.
QUESTION="En Oracle 19c aparece ORA-01552 al intentar utilizar el segmento de rollback SYSTEM para el tablespace SYSAUDIT. Explica las posibles causas y cómo diagnosticarlo mediante consultas de solo lectura, sin confirmar la causa ni proponer cambios."
PLAN=[
 {"id":"F01","query":"Oracle 19c ORA-01552 official cause action clone database","question":"Explica la causa oficial del error ORA-01552 y las circunstancias documentadas, distinguiendo hipótesis de hechos.","kind":"functional"},
 {"id":"F02","query":"Oracle 19c UNDO_TABLESPACE default behavior omitted startup manual management","question":"Explica las condiciones y excepciones de UNDO_TABLESPACE, en particular qué ocurre si se omite o si no existe el tablespace especificado.","kind":"functional"},
 {"id":"F03","query":"Oracle 19c ROLLBACK_SEGMENTS default value UNDO_MANAGEMENT AUTO","question":"Explica el comportamiento de ROLLBACK_SEGMENTS y su relación con UNDO_MANAGEMENT.","kind":"functional"},
 {"id":"S01","query":"Oracle 19c V$PARAMETER column NAME VALUE","question":"Consultar los parámetros de gestión de undo y rollback.","kind":"sql","view":"V$PARAMETER","values":["undo_management","undo_tablespace","undo_retention","rollback_segments"]},
 {"id":"S02","query":"Oracle 19c V$ROLLSTAT column USN STATUS XACTS","question":"Consultar identificador, estado y número de transacciones activas de cada segmento, sin excluir estados.","kind":"sql","view":"V$ROLLSTAT","values":[]},
 {"id":"S03","query":"Oracle 19c DBA_ROLLBACK_SEGS view column definitions","question":"Muestra nombre, tablespace y estado de todos los segmentos de rollback.","kind":"sql","view":"DBA_ROLLBACK_SEGS","values":[]},
]
# Reuse tested SQLGlot construction; extend only the bounded IN operation from AR24-C.
RENDER=B["RENDER"].replace('sql=q.sql(dialect=dialect,pretty=True)', '''if d["values"]:
    assert view=="V$PARAMETER" and "NAME" in schema[view]
    q=q.where(exp.In(this=exp.column("NAME"),expressions=[exp.Literal.string(v) for v in d["values"]]))
sql=q.sql(dialect=dialect,pretty=True)''')
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=Path("/opt/skynet-ar26"))
    parser.add_argument("--resume",type=Path,help="Reuse archived retrieval and unchanged blocks from AR26-B")
    a=parser.parse_args()
    os.umask(0o077)
    out=a.output/datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    out.mkdir(parents=True,exist_ok=False)
    print("RESULTS:",out,flush=True)
    def save(name,data):
        (out/name).write_text(json.dumps(data,ensure_ascii=False,indent=2))
    start=monotonic()
    with urlopen(C["MODEL_SERVER"]+"/props",timeout=15) as f:
        props=json.load(f)
    context=props["default_generation_settings"]["n_ctx"]
    save("manifest.json",{"question":QUESTION,"plan":PLAN,"context":context,"mode":"directed_live"})
    tick=monotonic()
    if a.resume:
        archived=json.loads((a.resume/"retrieval.json").read_text())
        raw,timings=archived["raw"],archived["timings"]
        prior={r["id"]:r for r in json.loads((a.resume/"blocks.json").read_text())}
    else:
        raw,timings=M["retrieve"](PLAN)
        prior={}
    save("retrieval.json",{"plan":PLAN,"raw":raw,"timings":timings})
    print("RETRIEVAL_SECONDS:",round(monotonic()-tick,3),flush=True)
    def generate(cid,system,user,schema=None):
        payload={"model":MODEL,"seed":42,"temperature":1.0,"max_tokens":512 if schema else 1024,
                 "dry_multiplier":0.0,"chat_template_kwargs":{"enable_thinking":False},
                 "messages":[{"role":"system","content":system},{"role":"user","content":user}]}
        if schema:
            payload["response_format"]={"type":"json_schema","json_schema":{"name":"sql_intent","strict":True,"schema":schema}}
        save(cid+"-request.json",payload)
        count=C["call"]("/v1/chat/completions/input_tokens",payload)["input_tokens"]
        if count+payload["max_tokens"]>context:
            raise ValueError("context_budget_exceeded")
        t=monotonic()
        result=C["call"]("/v1/chat/completions",payload)
        save(cid+"-response.json",result)
        choice=result["choices"][0]
        if choice["finish_reason"]!="stop":
            raise ValueError("generation_incomplete")
        text=choice["message"]["content"]
        if not text or not text.strip(): raise ValueError("empty_answer")
        metrics={"seconds":round(monotonic()-t,3),"usage":result.get("usage"),"preflight_tokens":count}
        if schema:
            text=json.loads(text)
            validate(text,schema)
        return text,metrics
    rows=[]
    for goal in PLAN:
        cid=goal["id"]
        if cid in prior and cid in ("F02","F03","S01","S02","S03") and prior[cid]["status"]!="incomplete":
            rows.append({**prior[cid],"reused_from":str(a.resume)})
            save("blocks.json",rows)
            print(cid,"REUSED",flush=True)
            continue
        row={"id":cid,"kind":goal["kind"],"question":goal["question"],"status":"incomplete"}
        try:
            response=raw[cid]
            if response["error"]: raise ValueError("tool_error")
            env=response["result"]
            if isinstance(env,str):env=json.loads(env)
            if env.get("isError"):raise ValueError("mcp_error")
            e=json.loads(env["content"][0]["text"])
            row["retrieval_status"]=e["status"]
            row["missing_exact"]=e.get("missing_exact",[])
            if e["status"]!="retrieved" or row["missing_exact"]:
                raise ValueError("evidence_unavailable_or_missing_exact")
            meta={s["label"]:s for s in e["sources"]}
            docs=[]
            for b in C["SOURCE_BOUNDARY"].split(e["documentation"]):
                h=C["SOURCE_HEADER"].match(b)
                if not h or h[1] not in meta:continue
                s=meta[h[1]]
                if s["product"]!="oracle-db" or s["version"]!="19c":
                    raise ValueError("version_scope_violation")
                docs.append((h[1],b[h.end():].strip()))
            if not docs:raise ValueError("no_scoped_documents")
            if goal["kind"]=="functional":
                if cid=="F01":
                    # Scope this error-catalog control to the exact Cause field.
                    # Actions are outside the user request; never forward them.
                    evidence=[]
                    for sid,body in docs:
                        match=re.search(r"(?ms)^\s*ORA-01552\b.*?(?=^\s*ORA-\d{5}\b|\Z)",body)
                        if not match:continue
                        section=match.group()
                        cause=re.search(r"(?is)\bCause\s*:\s*(.*?)(?=\bAction\s*:|\Z)",section)
                        if cause and re.search(r"(?i)\bAction\s*:",section):
                            evidence.append({"source":meta[sid],"text":cause.group(1).strip()})
                    if not evidence:raise ValueError("exact_cause_field_not_found")
                    save(cid+"-evidence.json",evidence)
                    # Preserve the authoritative statement verbatim. Do not
                    # substitute a model paraphrase for a documented cause.
                    text="**Causa oficial (texto original de Oracle):**\n\n> "+evidence[0]["text"].replace("\n","\n> ")+"\n\nLa cita describe las circunstancias documentadas; no acredita el estado de la base de datos investigada."
                    metrics={"seconds":0.0,"inference":False}
                    row.update(text=text,sources=[evidence[0]["source"]],metrics=metrics,status="literal_documentary_evidence")
                    rows.append(row)
                    save("blocks.json",rows)
                    print(cid,row["status"],metrics,flush=True)
                    continue
                splitter=DocumentSplitter(split_by="line",split_length=24,split_overlap=12)
                chunks=splitter.run(documents=[Document(id=sid,content=body,meta={"sid":sid}) for sid,body in docs])["documents"]
                valid=[d for d in chunks if d.content.strip() and d.content.strip() in dict(docs)[d.meta["sid"]]]
                if not valid:raise ValueError("no_literal_passages")
                store=InMemoryDocumentStore(bm25_tokenization_regex=r"(?u)\b[\w]+(?:[$./+#-][\w]+)*\b")
                store.write_documents(valid)
                hits=InMemoryBM25Retriever(document_store=store).run(query=goal["query"],top_k=3)["documents"]
                evidence=[]
                for d in hits:
                    sid=d.meta["sid"]
                    body=dict(docs)[sid]
                    pos=body.index(d.content.strip())
                    end=pos+len(d.content.strip())
                    before=body[:pos].splitlines(keepends=True)
                    after=body[end:].splitlines(keepends=True)
                    passage="".join(before[-12:])+body[pos:end]+"".join(after[:12])
                    evidence.append({"source":meta[sid],"text":passage})
                if not evidence:raise ValueError("no_ranked_evidence")
                save(cid+"-evidence.json",evidence)
                text,metrics=generate(cid,"Explica en español la evidencia técnica proporcionada. Conserva todas sus condiciones y excepciones. No añadas conclusiones externas al fragmento. No propongas modificaciones. Distingue hipótesis de hechos. No redactes SQL.",goal["question"]+"\n\n"+ "\n\n".join(x["text"] for x in evidence))
                row.update(text=text,sources=[x["source"] for x in evidence],metrics=metrics,status="functional_review_pending")
            else:
                view=goal["view"]
                section=B["extract"](view,"oracle",docs)
                if section is None:raise ValueError("no_schema")
                sid,evidence,cols=section
                values=goal["values"]
                if values:
                    # AR24-C contract, only for the directed parameter check.
                    schema={"type":"object","properties":{
                        "view":{"type":"string","enum":[view]},
                        "columns":{"type":"array","minItems":1,"maxItems":8,"items":{"type":"string","enum":list(cols)}},
                        "values":{"type":"array","minItems":1,"maxItems":len(values),"items":{"type":"string","enum":values}}
                    },"required":["view","columns","values"],"additionalProperties":False}
                    system="Selecciona una intención de consulta de lectura. Devuelve únicamente JSON con view, columns y values. Elige las columnas necesarias según el objetivo y la documentación. values contiene los nombres de parámetros para filtrar NAME mediante IN; para una vista sin filtro, devuelve []. No redactes SQL ni diagnóstico."
                    user=goal["question"]+"\nOpciones de columnas: "+json.dumps(list(cols))+"\nValores permitidos: "+json.dumps(values)+"\nDocumentación:\n"+sid+":\n"+evidence
                else:
                    # AR25 contract. No filter field, no ambiguity between empty arrays.
                    schema={"type":"object","properties":{
                        "decision":{"type":"string","enum":["select","abstain"]},
                        "view":{"type":"string","enum":[view]},
                        "columns":{"type":"array","minItems":0,"maxItems":12,"items":{"type":"string","enum":list(cols)}}
                    },"required":["decision","view","columns"],"additionalProperties":False}
                    system="Selecciona una intención SQL de solo lectura para el objetivo. Utiliza exclusivamente las columnas documentadas. Si falta una columna necesaria o la evidencia es insuficiente, devuelve decision abstain y columns []. Para select, elige las columnas necesarias. No generes SQL, filtros ni explicaciones."
                    user=goal["question"]+"\nProducto y versión: oracle-db 19c\nDocumentación:\n"+evidence+"\nColumnas permitidas: "+json.dumps(list(cols))
                intent,metrics=generate(cid,system,user,schema)
                row.update(intent=intent,metrics=metrics,sources=[meta[sid]],schema=cols)
                if intent.get("decision","select")=="abstain":
                    if intent["columns"]:raise ValueError("invalid_abstention")
                    raise ValueError("model_abstention")
                chosen=intent.get("values",[])
                if len(set(chosen))!=len(chosen):raise ValueError("duplicate_values")
                if values and set(chosen)!=set(values):raise ValueError("incomplete_parameter_filter")
                sql=subprocess.run([B["SQLPY"],"-c",RENDER],input=json.dumps({"view":view,"columns":intent["columns"],"values":chosen,"schema":{view:cols},"dialect":"oracle"}),text=True,capture_output=True,check=True).stdout
                row.update(sql=sql,status="sql_structural_pass")
        except Exception as exc:
            row.update(status="incomplete",error=repr(exc))
        rows.append(row)
        save("blocks.json",rows)
        print(cid,row["status"],row.get("metrics"),row.get("error",""),flush=True)
    lines=["# Diagnóstico Oracle 19c — ORA-01552",QUESTION,"","No se ha consultado la base de datos. No hay causa raíz confirmada."]
    for row in rows:
        lines.extend(["","## "+row["question"]])
        if row["status"]=="incomplete":
            lines.append("No se dispone de una respuesta validada para esta comprobación.")
            continue
        if row["kind"]=="functional":lines.append(row["text"])
        else:lines.extend(["~~~sql",row["sql"].rstrip(),"~~~","Consulta propuesta, no ejecutada. Revisar sus resultados antes de atribuir una causa."])
        lines.append("Fuentes suministradas a este bloque (ventanas físicas):")
        for s in {s["id"]:s for s in row["sources"]}.values():
            lines.append(f"- {s['file']}, páginas {s['pages']}, {s['product']} {s['version']}")
    lines.extend(["","## Limitaciones","No se ha establecido que la base sea un clon. Los parámetros no demuestran el uso operativo real de segmentos. Este diagnóstico requiere revisión semántica y resultados de las consultas."])
    report="\n".join(lines)+"\n"
    (out/"diagnosis.md").write_text(report)
    print(report,flush=True)
    print("TOTAL_SECONDS:",round(monotonic()-start,3),"RESULTS:",out,flush=True)
if __name__=="__main__":
    main()
