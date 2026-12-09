#!/usr/bin/env python3
"""AR28-A: one structured planning call; no execution or automatic retries.

Reuse AR06 native schema parsing, context count and technical anchors.
The legacy planner remains available unchanged.
"""
import json
import re
import time

SCHEMA={"type":"object","properties":{
    "clarification":{"type":"string"},
    "objectives":{"type":"array","minItems":0,"maxItems":8,"items":{
        "type":"object","properties":{
            "question":{"type":"string"},
            "query":{"type":"string"},
            "product":{"type":"string"},
            "version":{"type":"string"},
            "operation":{"type":"string","enum":["explain","sql_projection","unsupported_sql"]},
            "view":{"type":"string"}
        },"required":["question","query","product","version","operation","view"],
        "additionalProperties":False}}
},"required":["clarification","objectives"],"additionalProperties":False}

SYSTEM="""Eres el planificador de un asistente técnico que consulta documentación oficial local.
Planifica únicamente la petición ACTUAL. El historial sirve para resolver referencias y restricciones vigentes, no para volver a responder preguntas previas.
No redactes respuestas, SQL, comandos ni conclusiones. No afirmes que has inspeccionado un sistema real.
Usa el menor número de objetivos independientes necesario para cubrir la petición. No dividas un tema en subtemas redundantes.
Distingue una consulta informativa de una investigación de un problema real. En una consulta informativa, resuelve lo que se pide directamente; agrupa definición, comparación y relación de los mismos conceptos en un solo objetivo coherente si es posible. En diagnóstico interactivo, delimita solo el siguiente avance útil según los resultados ya aportados: normalmente un objetivo documental o una comprobación inocua y proporcionada al entorno, más la explicación imprescindible cuando proceda. No planifiques comprobaciones posteriores que dependan del resultado todavía desconocido. No repitas comprobaciones ya realizadas salvo motivo concreto. Si un dato del entorno es imprescindible, pide solo ese dato; no presupongas su valor. Si el usuario pide expresamente un procedimiento completo o varios objetivos independientes, respeta ese alcance. No suprimas identificadores explícitos ni requisitos de seguridad para reducir el número de objetivos. Mantén las restricciones de los contratos SQL.
Cada objetivo incluye question (requisito técnico concreto en español), query (búsqueda documental concisa en inglés, nunca una sentencia SQL), product y version (exactos si se conocen; cadena vacía si se desconocen), operation y view.
Operaciones disponibles:
- explain: recuperar documentación para explicar, comparar o interpretar resultados. view="".
- sql_projection: generar un SELECT de columnas documentadas de UNA sola vista candidata de Oracle Database o PostgreSQL, sin filtros, joins, cálculos, agrupaciones ni ordenación. view contiene exclusivamente su identificador, no una sentencia. query busca la definición de esa vista y sus columnas. La pregunta debe describir qué datos necesita el usuario, incluyendo la identidad de cada objeto cuando solicite identificarlos. Si solicita interpretar resultados, añade el objetivo explain correspondiente.
- unsupported_sql: la consulta solicitada exige operaciones no representables por sql_projection. view="". No sustituir un join, filtro o cálculo pedido por una proyección equivalente ficticia. query describe documentalmente el objetivo.
Solo planifica SQL si el usuario lo solicita o pide una comprobación concreta del estado de datos para la que SQL es pertinente. Una pregunta sobre el significado o resolución general de un error no pide inspección SQL de eventos del sistema.
Si faltan datos imprescindibles para una causa exacta o una recomendación específica, usa clarification para pedirlos de forma concreta. Puedes investigar los aspectos que sí pueden contestarse y pedir esos datos al final. No exijas versión para una explicación general cuando no sea necesaria. Si la petición no se puede contestar sin información adicional, puedes devolver objectives vacío y una aclaración no vacía.
Si no falta información, clarification="". No inventes productos, versiones, identificadores ni restricciones. Conserva los identificadores técnicos explícitos pertinentes y el alcance solicitado. Para un error documentado busca su definición oficial, causa y acción; no confundas una mención con la definición. Conserva las condiciones de aplicación. Respeta las restricciones de solo lectura y de fuentes locales. Devuelve solo JSON."""

def view_name(view):
    if re.fullmatch(r"(?i)(?:G?V\$[A-Z0-9_]+|(?:DBA|ALL|USER)_[A-Z0-9_]+)",view):
        return view.upper()
    if re.fullmatch(r"(?i)pg_[a-z0-9_]+",view):
        return view.lower()
    raise ValueError("invalid_projection_view")

def normalize(parsed, explicit, anchors):
    clarification=parsed["clarification"].strip()
    objectives=[]
    for i,item in enumerate(parsed["objectives"],1):
        g=dict(item)
        op=g["operation"]
        g["question"]=g["question"].strip()
        g["query"]=g["query"].strip()
        g["view"]=g["view"].strip()
        if not g["question"] or not g["query"]:
            raise ValueError("empty_objective")
        # A retrieval query is data, never SQL to execute. The structured
        # view is authoritative for schema discovery; do not copy SQL clauses.
        sql_like=";" in g["query"] or bool(re.search(r"(?is)\bSELECT\s+.+?\s+FROM\s+",g["query"]))
        if op=="sql_projection":
            g["view"]=view_name(g["view"])
            if sql_like:
                retained=sorted(set(anchors(g["query"])) & explicit)
                g["query"]=" ".join(x for x in [g["product"],g["version"],g["view"],"view columns definition",*retained] if x)
                g["search_repaired"]=True
            elif g["view"].upper() not in set(anchors(g["query"])):
                g["query"]+=" "+g["view"]
        elif g["view"]:
            raise ValueError("unexpected_view")
        elif op=="unsupported_sql" and sql_like:
            # This route will not perform a retrieval. Keep explicit
            # identifiers for scope accounting and retain the original goal.
            retained=sorted(set(anchors(g["query"])) & explicit)
            g["query"]=" ".join(x for x in [g["product"],g["version"],"SQL operation documentation",*retained] if x)
            g["search_repaired"]=True
        # A malformed explanation search is still rejected, not executed.
        if ";" in g["query"] or re.search(r"(?is)\bSELECT\s+.+?\s+FROM\s+",g["query"]):
            raise ValueError("search_query_is_sql")
        found=set(anchors(g["query"]))
        g.update(id=f"O{i:02d}",sql_requested=op=="sql_projection",
                 user_anchors=sorted(found & explicit),
                 hypothesis_anchors=sorted(found-explicit))
        objectives.append(g)
    if not objectives and not clarification:
        raise ValueError("empty_plan")
    if objectives:
        missing=explicit-{a for g in objectives for a in g["user_anchors"]}
        if missing:
            raise ValueError("Planner omitted explicit identifiers: "+", ".join(sorted(missing)))
    return objectives,clarification

def make_plan(question,save,explicit_user_text,legacy,system=SYSTEM,schema=SCHEMA):
    C,R=legacy["C"],legacy["R"]
    payload={"model":"/mnt/modelos/gguf/gemma-4-26B-A4B-it-Q8_0.gguf",
        "max_output_tokens":1024,
        "extra_params":{"seed":42,"chat_template_kwargs":{"enable_thinking":False}},
        "input":[{"role":"system","content":system},{"role":"user","content":question}],
        "text":{"format":{"type":"json_schema","name":"technical_plan","strict":True,"schema":schema}}}
    save("request.json",payload)
    budget=C["preflight"](payload,65536)
    save("budget.json",budget)
    if not budget["fits"]:raise ValueError("Planning context exceeded")
    tick=time.monotonic()
    response=C["call"]("/v1/responses",payload)
    save("response.json",response)
    save("metrics.json",{"seconds":round(time.monotonic()-tick,2),"usage":response.get("usage"),"status":response.get("status")})
    if response["status"]!="completed":raise ValueError("Incomplete planning response")
    text="".join(part["text"] for item in response["output"] if item["type"]=="message"
                 for part in item["content"] if part["type"]=="output_text")
    parsed=C["parse_structured_output"](text,schema)
    save("structured-plan.json",parsed)
    plan,clarification=normalize(parsed,set(R["anchors"](explicit_user_text)),R["anchors"])
    save("plan.json",{"objectives":plan,"clarification":clarification})
    return plan,clarification
