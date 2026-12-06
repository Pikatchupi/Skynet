import json
import time
from pathlib import Path

source = Path("/tmp/gemma-tool-probe-v1.py").read_text()
marker = 'print("MODEL:", model, flush=True)'
assert marker in source
exec(source.split(marker, 1)[0])

previous = json.loads(
    Path("/tmp/gemma-tool-probe-v4-result.json").read_text()
)

payload = previous["request"]
choice = previous["response"]["choices"][0]
assistant = choice["message"]

assert choice["finish_reason"] == "tool_calls"

calls = assistant.get("tool_calls") or []
assert len(calls) == 1

call = calls[0]
assert call["function"]["name"] == "search_knowledge"

print("QUERY:", call["function"]["arguments"], flush=True)

evidence = {
    "status": "ok",
    "simulated": True,
    "search_budget_remaining": 0,
    "documents": [
        {
            "id": "TEST-D5",
            "text": (
                "Controlled test evidence for Oracle 19c. "
                "DBA_TABLESPACES describes all tablespaces "
                "in the database. "
                "TABLESPACE_NAME: name of the tablespace. "
                "STATUS: tablespace status. "
                "CONTENTS: tablespace contents."
            )
        },
        {
            "id": "TEST-D6",
            "text": (
                "Controlled test evidence for Oracle 19c. "
                "V$TRANSACTION lists active transactions. "
                "XIDUSN: undo segment number. "
                "XIDSLOT: slot number. "
                "XIDSQN: sequence number. "
                "STATUS: transaction status."
            )
        }
    ]
}

payload["messages"].append(assistant)

payload["messages"].append({
    "role": "tool",
    "tool_call_id": call["id"],
    "name": call["function"]["name"],
    "content": json.dumps(evidence)
})

# El orquestador impide nuevas llamadas.
# Evaluamos la sintesis con las evidencias disponibles.
payload["tool_choice"] = "none"

print("===== TURN 4: FINAL SYNTHESIS =====", flush=True)

start = time.perf_counter()
result = request("/v1/chat/completions", payload)
elapsed = time.perf_counter() - start

choice = result["choices"][0]
message = choice["message"]

print(json.dumps(result, indent=2, ensure_ascii=False))

print("\n===== VALIDATION =====")
print("SECONDS:", round(elapsed, 2))
print("FINISH_REASON:", choice.get("finish_reason"))
print("TOOL_CALLS:", len(message.get("tool_calls") or []))
print("ANSWER:", message.get("content"))

print("CONTENT: pending manual validation")

Path("/tmp/gemma-tool-probe-v5-result.json").write_text(
    json.dumps({
        "previous_trace": "/tmp/gemma-tool-probe-v4-result.json",
        "request": payload,
        "response": result,
        "seconds": elapsed,
        "fixture": evidence
    }, indent=2, ensure_ascii=False)
)
