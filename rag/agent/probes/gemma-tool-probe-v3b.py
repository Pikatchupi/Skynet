import json
import time
from pathlib import Path

source = Path("/tmp/gemma-tool-probe-v1.py").read_text()
marker = 'print("MODEL:", model, flush=True)'
assert marker in source
exec(source.split(marker, 1)[0])

messages = [
    {
        "role": "system",
        "content": (
            "Eres un asistente tecnico especializado en bases "
            "de datos. Debes llamar a search_knowledge antes de responder cuando el usuario solicite consultar documentacion. Tus conocimientos internos no constituyen evidencia. No puedes afirmar que has verificado informacion sin obtener resultados de una herramienta. Investiga utilizando la documentacion "
            "disponible. Basa las afirmaciones tecnicas en "
            "evidencias recuperadas. Si la informacion es "
            "insuficiente, puedes realizar nuevas busquedas. "
            "No inventes vistas, columnas ni resultados. "
            "Cita los identificadores de las evidencias. "
            "No ejecutes comandos ni propongas modificaciones."
        )
    },
    {
        "role": "user",
        "content": (
            "En Oracle 19c aparece ORA-01552 al intentar "
            "utilizar el segmento de rollback SYSTEM para "
            "el tablespace SYSAUDIT. Explica las posibles "
            "causas y proporciona consultas SQL de solo "
            "lectura para diagnosticar el problema. "
            "Verifica los nombres de vistas y columnas "
            "en la documentacion oficial local. "
            "No utilices Internet."
        )
    }
]

payload["messages"] = messages

trace = []
root = Path("/tmp/gemma-tool-probe-v3b-result.json")

def run_turn(number):
    print(f"\n===== TURN {number} =====", flush=True)

    start = time.perf_counter()
    result = request("/v1/chat/completions", payload)
    elapsed = time.perf_counter() - start

    trace.append({
        "turn": number,
        "request": json.loads(json.dumps(payload)),
        "response": result,
        "seconds": elapsed
    })

    root.write_text(
        json.dumps(trace, indent=2, ensure_ascii=False)
    )

    print(json.dumps(result, indent=2, ensure_ascii=False))
    print("SECONDS:", round(elapsed, 2))

    choice = result["choices"][0]
    message = choice["message"]
    calls = message.get("tool_calls") or []

    print("FINISH_REASON:", choice.get("finish_reason"))
    print("TOOL_CALLS:", len(calls))

    for call in calls:
        print("FUNCTION:", call["function"]["name"])
        print("ARGUMENTS:", call["function"]["arguments"])

    return message, calls

# Primera decision autonoma.
assistant, calls = run_turn(1)

if not calls:
    print("RESULT: FAIL - No initial search")
    raise SystemExit(1)

messages.append(assistant)

# Evidencia deliberadamente incompleta.
for call in calls:
    if call["function"]["name"] != "search_knowledge":
        raise RuntimeError("Unexpected tool")

    args = call["function"]["arguments"]

    if isinstance(args, str):
        args = json.loads(args)

    query = args["query"]

    if "ORA-01552" in query.upper():
        evidence = {
            "status": "ok",
            "simulated": True,
            "documents": [
                {
                    "id": "TEST-D1",
                    "product": "Oracle Database",
                    "version": "19c",
                    "text": (
                        "ORA-01552: cannot use system "
                        "rollback segment for non-system "
                        "tablespace."
                    )
                }
            ]
        }
    else:
        evidence = {
            "status": "no_results",
            "simulated": True,
            "documents": []
        }

    messages.append({
        "role": "tool",
        "tool_call_id": call["id"],
        "name": call["function"]["name"],
        "content": json.dumps(evidence)
    })

# Comprobar si detecta que necesita investigar mas.
assistant2, calls2 = run_turn(2)

print("\n===== A03 VALIDATION =====")

if calls2:
    print("ITERATIVE_TOOL_CALLING: PASS")
    print("QUERY_QUALITY: pending manual validation")
else:
    print("ITERATIVE_TOOL_CALLING: REVIEW")
    print("ANSWER:", assistant2.get("content"))

print("TRACE:", root)
