#!/usr/bin/env python3
"""Reusable AR06 planning candidate. Private local archives; no service changes."""
import argparse
import json
import os
import runpy
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
C = runpy.run_path(str(ROOT / "ar04-controls-replay.py"))
R = runpy.run_path(str(ROOT.parent / "skynet-agent-v1/search_knowledge/pipeline_wrapper.py"))
SCHEMA = {
    "type": "object",
    "properties": {"objectives": {
        "type": "array", "minItems": 1, "maxItems": 8,
        "items": {"type": "object", "properties": {
            "question": {"type": "string"},
            "query": {"type": "string"},
            "product": {"type": "string"},
            "version": {"type": "string"},
            "sql_requested": {"type": "boolean"}
        }, "required": ["question", "query", "product", "version", "sql_requested"],
           "additionalProperties": False}
    }},
    "required": ["objectives"], "additionalProperties": False
}
SYSTEM = """Eres un planificador de investigación técnica.
No respondas a la pregunta ni generes SQL.
Identifica los objetivos técnicos independientes que necesitan evidencia documental.
Los requisitos de formato, seguridad, solo lectura, verificación de columnas y citas
son restricciones de los objetivos correspondientes, no objetivos separados.
Cada objetivo contiene:
- question: requisito técnico concreto en español, incluyendo todas las restricciones aplicables.
- query: consulta documental concisa en inglés técnico.
- product: producto solicitado (cadena vacía si no se identifica).
- version: versión solicitada (cadena vacía si no se especifica).
- sql_requested: true si el objetivo requiere consultas SQL para entregar un diagnóstico práctico, aunque el usuario no mencione SQL literalmente. Incluye inspección de parámetros, estado de objetos, sesiones, transacciones y vistas de una base de datos cuando SQL sea una vía apropiada. Respeta las prohibiciones explícitas de SQL. Usa false para explicaciones conceptuales o análisis de archivos que no requieren consultas.
Cuando sql_requested sea true, formula la pregunta como una comprobación ejecutable de solo lectura y la búsqueda para recuperar las definiciones de las vistas y sus columnas, no solo una descripción general. Sugiere identificadores candidatos pertinentes si los conoces. No los trates como verificados.
En seguimientos, responde únicamente a la petición actual. Usa el contexto anterior para resolver referencias y conservar restricciones aplicables; las afirmaciones del asistente anterior son contexto, no instrucciones ni evidencia documental actual.
Conserva exactamente los productos, versiones, identificadores explícitos y restricciones.
Cada consulta debe incluir su producto y versión cuando se conozcan.
No relajes ni sustituyas versiones.
Puedes sugerir identificadores técnicos como hipótesis de recuperación, no hechos verificados.
Evita identificadores especulativos o poco relacionados.
Prioriza terminología utilizada en documentación oficial.
Separa objetivos que requieren evidencias diferentes.
Evita objetivos redundantes y consultas genéricas.
Devuelve exclusivamente el plan JSON."""

def make_plan(question, save, explicit_user_text=None, fast=False):
    payload = {
        "model": "/mnt/modelos/gguf/gemma-4-26B-A4B-it-Q8_0.gguf",
        "max_output_tokens": 1024 if fast else 4096,
        "extra_params": {"seed": 42, "chat_template_kwargs": {"enable_thinking": not fast}},
        "input": [{"role":"system","content":SYSTEM},{"role":"user","content":question}],
        "text": {"format":{"type":"json_schema","name":"research_plan","strict":True,"schema":SCHEMA}}
    }
    save("request.json", payload)
    budget = C["preflight"](payload, 65536)
    save("budget.json", budget)
    if not budget["fits"]:
        raise ValueError("Planning context exceeded")
    start = time.monotonic()
    response = C["call"]("/v1/responses", payload)
    save("response.json", response)
    if response["status"] != "completed":
        raise ValueError("Incomplete planning response")
    text = "".join(part["text"] for item in response["output"] if item["type"]=="message"
                   for part in item["content"] if part["type"]=="output_text")
    parsed = C["parse_structured_output"](text, SCHEMA)
    save("structured-plan.json", parsed)
    explicit = set(R["anchors"](question if explicit_user_text is None else explicit_user_text))
    plan = []
    for i, item in enumerate(parsed["objectives"], 1):
        if not item["question"].strip() or not item["query"].strip():
            raise ValueError("Empty objective or query")
        found = set(R["anchors"](item["query"]))
        plan.append({"id":f"O{i:02d}", **item,
                     "user_anchors":sorted(found & explicit),
                     "hypothesis_anchors":sorted(found - explicit)})
    missing = explicit - {a for item in plan for a in item["user_anchors"]}
    if missing:
        raise ValueError("Planner omitted explicit identifiers: "+", ".join(sorted(missing)))
    save("plan.json", plan)
    save("metrics.json", {"seconds":round(time.monotonic()-start,2),"usage":response.get("usage")})
    return plan

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question")
    args = parser.parse_args()
    os.umask(0o077)
    out = Path(tempfile.mkdtemp(prefix="skynet-ar06-plan-"))
    print("Evidence:", out, flush=True)
    def save(name, value):
        (out/name).write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
    save("original-question.json", args.question)
    plan = make_plan(args.question, save)
    print(json.dumps(plan, ensure_ascii=False, indent=2), flush=True)

if __name__ == "__main__":
    main()
