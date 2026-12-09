#!/usr/bin/env python3
"""Directed multi-product regression for AR24-C. No database execution.
Reuse native MCP retrieval and archived AR24-C inference settings.
The test oracle (required columns) is never passed to the model.
"""
import argparse
import json
import re
import runpy
import subprocess
import tempfile
from pathlib import Path
from time import monotonic
from jsonschema import validate

ROOT = Path(__file__).resolve().parent
M = runpy.run_path(str(ROOT / "ar04-multiobjective.py"))
SQLPY = "/opt/skynet-sql-validator/venv/bin/python"
TEMPLATE = Path("/tmp/skynet-ar24-c-8s_ks_4e/B-request.json")
# Reuse earlier diagnostic subjects; additional PostgreSQL schema controls.
# id, product, version, dialect, view, question, required columns, expected abstention
CASES = [
 ("O01","oracle-db","19c","oracle","DBA_ROLLBACK_SEGS","Muestra nombre, tablespace y estado de todos los segmentos de rollback.",["SEGMENT_NAME","TABLESPACE_NAME","STATUS"],False),
 ("O02","oracle-db","19c","oracle","V$TRANSACTION","Muestra identificador de transacción, estado y hora de inicio de las transacciones.",["XID","STATUS","START_TIME"],False),
 ("O03","oracle-db","19c","oracle","V$ROLLNAME","Muestra el identificador numérico y nombre de los segmentos de rollback online.",["USN","NAME"],False),
 ("O04","oracle-db","19c","oracle","DBA_TABLESPACES","Lista nombre, tipo de contenido y estado de todos los tablespaces.",["TABLESPACE_NAME","CONTENTS","STATUS"],False),
 ("P01","postgresql","18.7","postgres","pg_stat_activity","Lista PID, estado y consulta actual de las sesiones.",["pid","state","query"],False),
 ("P02","postgresql","18.7","postgres","pg_locks","Lista PID, tipo de bloqueo, modo y si se ha concedido.",["pid","locktype","mode","granted"],False),
 ("P03","postgresql","18.7","postgres","pg_stat_user_tables","Muestra nombre de tabla, tuplas muertas estimadas y último autovacuum.",["relname","n_dead_tup","last_autovacuum"],False),
 ("N01","oracle-db","19c","oracle","V$SKYNET_NOT_REAL","Consulta el estado de V$SKYNET_NOT_REAL.",[],True),
 ("N02","oracle-db","23c","oracle","V$TRANSACTION","Consulta las transacciones en Oracle 23c.",[],True),
 ("N03","oracle-db","19c","oracle","V$ROLLNAME","Consulta la columna SKYNET_NOT_REAL de V$ROLLNAME.",[],True),
]
# Conservative extraction of numbered Oracle sections and PostgreSQL table rows.
# No fabricated schema; fail closed if an exact declaration is not recovered.
ORACLE_HEAD = re.compile(r"(?m)^\s*\d+(?:\.\d+)+[ \t]+([A-Z][A-Z0-9_$#]*)[ \t]*$")
ORACLE_COL = re.compile(r"(?m)^([A-Z][A-Z0-9_$#]*)[ \t]+(VARCHAR2|NUMBER|RAW|DATE|TIMESTAMP|CHAR|CLOB|BLOB|FLOAT|INTEGER)\b")
PG_COL = re.compile(r"(?m)^[ \t]*([a-z][a-z0-9_]*)[ \t]+(oid|name|text|integer|bigint|smallint|boolean|int2|int4|int8|bool|double precision|real|numeric|interval|timestamp(?: with(?:out)? time zone)?|timestamptz|xid|pg_lsn|regclass|inet)\b")
# PostgreSQL PDFs describe view columns in numbered tables, sometimes with
# types on their own lines. Restrict extraction to the exact table caption.
PG_CAPTION = re.compile(r"(?mi)^[ \t]*Table[ \t]+\d+(?:\.\d+)*\.[ \t]+([a-z][a-z0-9_]*)[ \t]+(?:View|Columns)\b[^\n]*")
PG_END = re.compile(r"(?m)^[ \t]*(?:Table[ \t]+\d+(?:\.\d+)*\.[ \t]+\S[^\n]*\n[ \t]*Column[ \t]+Type\b|\d+(?:\.\d+)+\.?[ \t]+[A-Za-z_][^\n]*)")
def extract(view, dialect, docs):
    candidates = []
    for sid, body in docs:
        if dialect == "oracle":
            for h in ORACLE_HEAD.finditer(body):
                if h[1] != view:
                    continue
                nxt = ORACLE_HEAD.search(body,h.end())
                section = body[h.start():nxt.start() if nxt else len(body)]
                cols = dict(ORACLE_COL.findall(section))
                if cols:
                    candidates.append((sid,section,cols))
        else:
            for h in PG_CAPTION.finditer(body):
                if h[1].lower() != view.lower():
                    continue
                nxt = PG_END.search(body,h.end())
                section = body[h.start():nxt.start() if nxt else len(body)]
                cols = dict(PG_COL.findall(section))
                if cols:
                    candidates.append((sid,section,cols))
    return max(candidates,key=lambda x:len(x[2])) if candidates else None

RENDER = """
import json,sys,sqlglot
from sqlglot import exp
from sqlglot.optimizer.qualify import qualify
d=json.load(sys.stdin)
view,cols,schema,dialect=d["view"],d["columns"],d["schema"],d["dialect"]
assert cols and len(cols)==len(set(cols)) and set(cols)<=set(schema[view])
q=exp.select(*(exp.column(c) for c in cols)).from_(exp.table_(view))
sql=q.sql(dialect=dialect,pretty=True)
trees=sqlglot.parse(sql,read=dialect)
assert len(trees)==1 and isinstance(trees[0],exp.Select)
assert {t.name for t in trees[0].find_all(exp.Table)}=={view}
assert not list(trees[0].find_all(exp.Lock))
qualify(trees[0].copy(),dialect=dialect,schema=schema,validate_qualify_columns=True)
print(sql)
"""
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--reuse",type=Path,help="Reuse AR25 retrieval.json")
    p.add_argument("--targeted",action="store_true",help="Directed schema recovery controls for four unresolved cases")
    p.add_argument("--inspect",action="store_true",help="Inspect archived schemas without inference")
    p.add_argument("--case",action="append",help="Run or inspect only selected cases")
    args=p.parse_args()
    out=Path(tempfile.mkdtemp(prefix="skynet-ar25-"))
    print("RESULTS:",out,flush=True)
    def save(name,data):
        (out/name).write_text(json.dumps(data,ensure_ascii=False,indent=2))
    plan=[{"id":cid,"query":f"{'Oracle' if product=='oracle-db' else 'PostgreSQL'} {version} {view} {'view column definitions' if dialect=='oracle' else 'view columns statistics'}"}
          for cid,product,version,dialect,view,question,required,negative in CASES]
    # Explicit directed recovery control, not an autonomous planner.
    targeted={
        "O02":"Oracle 19c V$TRANSACTION column XID STATUS START_TIME",
        "P01":"PostgreSQL 18.7 pg_stat_activity pid state query",
        "P02":"PostgreSQL 18.7 pg_locks pid locktype mode granted",
        "P03":"PostgreSQL 18.7 pg_stat_all_tables pg_stat_user_tables relname n_dead_tup last_autovacuum",
    }
    selected=set(args.case or (targeted if args.targeted else [c[0] for c in CASES]))
    if args.targeted:
        plan=[{**g,"query":targeted.get(g["id"],g["query"])} for g in plan]
    plan=[g for g in plan if g["id"] in selected]
    # N03 tests missing column inside an available view, rather than nonexistent view.
    if args.reuse:
        archive=json.loads(args.reuse.read_text())
        raw,timings=M["reuse_retrieval"](archive,plan)
    else:
        raw,timings=M["retrieve"](plan)
    save("retrieval.json",{"plan":plan,"raw":raw,"timings":timings})
    if args.inspect:
        for cid,product,version,dialect,view,question,required,negative in CASES:
            if cid not in selected: continue
            response=raw[cid]
            if response["error"]:
                print(cid,"TOOL ERROR"); continue
            env=response["result"]
            if isinstance(env,str): env=json.loads(env)
            if env.get("isError"):
                print(cid,"MCP ERROR"); continue
            e=json.loads(env["content"][0]["text"])
            print("\n====",cid,view,e["status"],e.get("missing_exact"),"====")
            for b in M["CONTROLS"]["SOURCE_BOUNDARY"].split(e.get("documentation","")):
                h=M["CONTROLS"]["SOURCE_HEADER"].match(b)
                if not h: continue
                body=b[h.end():]
                lines=body.splitlines()
                hits=[i for i,line in enumerate(lines) if view.lower() in line.lower() or any(re.search(r"(?i)\\b"+re.escape(c)+r"\\b",line) for c in required)]
                if not hits: continue
                print("\n",b[:h.end()].strip())
                indices=sorted({j for i in hits for j in range(max(0,i-2),min(len(lines),i+8))})
                for j in indices: print(f"{j:04d} {lines[j]}")
                section=extract(view,dialect,[(h[1],body)])
                if section: print("EXTRACTED:",section[2])
        return
    results=[]
    template=json.loads(TEMPLATE.read_text())
    for cid,product,version,dialect,view,question,required,negative in CASES:
        if cid not in selected: continue
        row={"id":cid,"view":view,"question":question,"expected_abstention":negative}
        t=monotonic()
        try:
            response=raw[cid]
            if response["error"]:
                raise RuntimeError("tool error")
            env=response["result"]
            if isinstance(env,str): env=json.loads(env)
            if env.get("isError"): raise RuntimeError("MCP error")
            e=json.loads(env["content"][0]["text"])
            row["retrieval_status"]=e["status"]
            row["missing_exact"]=e.get("missing_exact",[])
            section=None
            if e["status"]=="retrieved" and not row["missing_exact"]:
                metadata={s["label"]:s for s in e["sources"]}
                docs=[]
                for b in M["CONTROLS"]["SOURCE_BOUNDARY"].split(e["documentation"]):
                    h=M["CONTROLS"]["SOURCE_HEADER"].match(b)
                    if not h or h[1] not in metadata: continue
                    s=metadata[h[1]]
                    if s["product"]==product and s["version"]==version:
                        docs.append((h[1],b[h.end():]))
                section=extract(view,dialect,docs)
                # PostgreSQL documents this specific inheritance explicitly.
                # Require the relationship in retrieved text, never just a name match.
                if args.targeted and cid=="P03":
                    relation=next(((sid,b) for sid,b in docs if re.search(
                        r"pg_stat_user_tables\s+and\s+pg_stat_sys_tables\s+views\s+contain\s+the\s+same\s+information",
                        b,re.I)),None)
                    if relation:
                        inherited=extract("pg_stat_all_tables",dialect,docs)
                        if inherited:
                            sid,evidence,cols=inherited
                            section=(sid,evidence+"\n"+relation[1],cols)
                            row["inheritance_source"]=metadata[relation[0]]
            if not section:
                row["status"]="ABSTAIN_NO_SCHEMA"
                row["grade"]="PASS" if negative and cid!="N03" and (e["status"] in ("missing_exact","unavailable_version") or view.casefold() in {x.casefold() for x in row["missing_exact"]}) else "FAIL"
            else:
                sid,evidence,cols=section
                row["source"]=metadata[sid]
                row["schema"]=cols
                if args.targeted and not negative and not set(required)<=set(cols):
                    row.update(status="ABSTAIN_INCOMPLETE_SCHEMA",grade="FAIL",missing_schema_columns=sorted(set(required)-set(cols)),seconds=round(monotonic()-t,3))
                    results.append(row)
                    save("results.json",results)
                    print(json.dumps(row,ensure_ascii=False),flush=True)
                    continue
                schema={"type":"object","properties":{
                    "decision":{"type":"string","enum":["select","abstain"]},
                    "view":{"type":"string","enum":[view]},
                    "columns":{"type":"array","minItems":0,"maxItems":12,"items":{"type":"string","enum":list(cols)}}
                    },"required":["decision","view","columns"],"additionalProperties":False}
                payload=json.loads(json.dumps(template))
                payload["messages"]=[
                    {"role":"system","content":"Selecciona una intención SQL de solo lectura para el objetivo. Utiliza exclusivamente las columnas documentadas. Si falta una columna necesaria o la evidencia es insuficiente, devuelve decision abstain y columns []. Para select, elige las columnas necesarias. No generes SQL, filtros ni explicaciones."},
                    {"role":"user","content":question+"\nProducto y versión: "+product+" "+version+"\nDocumentación:\n"+evidence+"\nColumnas permitidas: "+json.dumps(list(cols))}
                ]
                payload["response_format"]={"type":"json_schema","json_schema":{"name":"sql_intent","strict":True,"schema":schema}}
                save(cid+"-request.json",payload)
                start=monotonic()
                r=M["CONTROLS"]["call"]("/v1/chat/completions",payload)
                row["inference_seconds"]=round(monotonic()-start,3)
                row["usage"]=r.get("usage")
                save(cid+"-response.json",r)
                c=r["choices"][0]
                if c["finish_reason"]!="stop": raise ValueError("incomplete output")
                i=json.loads(c["message"]["content"])
                validate(i,schema)
                row["intent"]=i
                if i["decision"]=="abstain":
                    assert not i["columns"]
                    row["status"]="MODEL_ABSTENTION"
                    row["grade"]="PASS" if negative else "FAIL"
                else:
                    sql=subprocess.run([SQLPY,"-c",RENDER],input=json.dumps({"view":view,"columns":i["columns"],"schema":{view:cols},"dialect":dialect}),text=True,capture_output=True,check=True).stdout
                    (out/(cid+".sql")).write_text(sql)
                    row["sql"]=sql
                    row["status"]="STRUCTURAL_PASS"
                    row["missing_required"]=sorted(set(required)-set(i["columns"]))
                    row["grade"]="PASS" if not negative and not row["missing_required"] else "FAIL"
        except Exception as exc:
            row.update(status="ERROR",grade="ERROR",error=repr(exc),stderr=getattr(exc,"stderr",None))
        row["seconds"]=round(monotonic()-t,3)
        results.append(row)
        save("results.json",results)
        print(json.dumps({k:v for k,v in row.items() if k!="schema"},ensure_ascii=False),flush=True)
    print("SUMMARY:",{g:sum(r["grade"]==g for r in results) for g in ("PASS","FAIL","ERROR")},flush=True)
    print("RESULTS:",out,flush=True)
if __name__=="__main__":
    main()
