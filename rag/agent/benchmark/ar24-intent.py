#!/usr/bin/env python3
"""AR24-C: constrained intent, archived schema; isolated SQLGlot renderer.
Run with Haystack venv. No database connection or retrieval.
"""
import json
import re
import runpy
import subprocess
import tempfile
from pathlib import Path
from time import monotonic
from jsonschema import validate

ROOT = Path(__file__).resolve().parent
call = runpy.run_path(str(ROOT / "ar04-controls-replay.py"))["call"]
BASE = Path("/tmp/skynet-ar22-6jxs0_al")
SQLPY = "/opt/skynet-sql-validator/venv/bin/python"
out = Path(tempfile.mkdtemp(prefix="skynet-ar24-c-"))
print("RESULTS:", out, flush=True)
renderer = """
import json, sys, sqlglot
from sqlglot import exp
from sqlglot.optimizer.qualify import qualify
d = json.load(sys.stdin)
i, schema = d["intent"], d["schema"]
assert i["view"] in schema
assert set(i["columns"]) <= set(schema[i["view"]])
assert len(i["columns"]) == len(set(i["columns"]))
q = exp.select(*(exp.column(c) for c in i["columns"])).from_(exp.table_(i["view"]))
if i["values"]:
    assert i["view"] == "V$PARAMETER"
    q = q.where(exp.In(this=exp.column("NAME"), expressions=[exp.Literal.string(v) for v in i["values"]]))
sql = q.sql(dialect="oracle", pretty=True)
trees = sqlglot.parse(sql, read="oracle")
assert len(trees) == 1 and isinstance(trees[0], exp.Select)
assert {t.name for t in trees[0].find_all(exp.Table)} == {i["view"]}
qualify(trees[0].copy(), dialect="oracle", schema=schema, validate_qualify_columns=True)
print(sql)
"""
# Directed vocabulary controls, not autonomous extraction of permitted values.
values = ["undo_management", "undo_tablespace", "undo_retention", "rollback_segments"]
for name, view, objective in [
    ("A", "V$PARAMETER", "Consultar la configuración de gestión de undo y rollback relacionada con ORA-01552."),
    ("B", "V$ROLLSTAT", "Consultar identificador, estado y número de transacciones activas de cada segmento, sin excluir estados."),
]:
    payload = json.loads((BASE / f"{name}-request.json").read_text())
    evidence = payload["messages"][-1]["content"].split("EVIDENCIA ",1)[1]
    cols = dict(re.findall(r"(?m)^([A-Z][A-Z0-9_#$]*) (NUMBER|VARCHAR2)\b", evidence))
    assert {"NAME","VALUE"} <= cols.keys() if name == "A" else {"USN","STATUS","XACTS"} <= cols.keys()
    value_schema = {"type":"array","maxItems":4 if name=="A" else 0,"minItems":1 if name=="A" else 0,"items":{"type":"string","enum":values}}
    schema = {"type":"object","properties":{
        "view":{"type":"string","enum":[view]},
        "columns":{"type":"array","minItems":1,"maxItems":8,"items":{"type":"string","enum":list(cols)}},
        "values":value_schema
    },"required":["view","columns","values"],"additionalProperties":False}
    payload["messages"] = [
        {"role":"system","content":"Selecciona una intención de consulta de lectura. Devuelve únicamente JSON con view, columns y values. Elige las columnas necesarias según el objetivo y la documentación. values contiene los nombres de parámetros para filtrar NAME mediante IN; para una vista sin filtro, devuelve []. No redactes SQL ni diagnóstico."},
        {"role":"user","content":objective+"\nOpciones de columnas: "+json.dumps(list(cols))+"\nValores permitidos: "+json.dumps(values if name=="A" else [])+"\nDocumentación:\n"+evidence}
    ]
    payload["response_format"]={"type":"json_schema","json_schema":{"name":"sql_intent","strict":True,"schema":schema}}
    payload["max_tokens"]=512
    (out/f"{name}-request.json").write_text(json.dumps(payload,ensure_ascii=False,indent=2))
    t=monotonic()
    r=call("/v1/chat/completions",payload)
    (out/f"{name}-response.json").write_text(json.dumps(r,ensure_ascii=False,indent=2))
    choice=r["choices"][0]
    print("\nCASE",name,"SECONDS",round(monotonic()-t,3),"FINISH",choice["finish_reason"],"USAGE",r.get("usage"),flush=True)
    print("RAW",choice["message"]["content"],flush=True)
    try:
        assert choice["finish_reason"]=="stop"
        intent=json.loads(choice["message"]["content"])
        validate(intent,schema)
        assert len(intent["values"])==len(set(intent["values"]))
        sql=subprocess.run([SQLPY,"-c",renderer],input=json.dumps({"intent":intent,"schema":{view:cols}}),text=True,capture_output=True,check=True).stdout
        (out/f"{name}.sql").write_text(sql)
        print("SQL:",sql,"STRUCTURAL PASS; semantic review pending",flush=True)
    except Exception as e:
        print("FAIL:",repr(e),getattr(e,"stderr",""),flush=True)
print("RESULTS:",out)
