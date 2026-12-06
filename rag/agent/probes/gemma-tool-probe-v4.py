import json
import time
from pathlib import Path

source = Path("/tmp/gemma-tool-probe-v1.py").read_text()
marker = 'print("MODEL:", model, flush=True)'
assert marker in source
exec(source.split(marker, 1)[0])

trace = json.loads(
    Path("/tmp/gemma-tool-probe-v3b-result.json").read_text()
)

last = trace[-1]
payload = last["request"]
choice = last["response"]["choices"][0]
assistant = choice["message"]

assert choice["finish_reason"] == "tool_calls"

calls = assistant.get("tool_calls") or []
assert len(calls) == 1
call = calls[0]

assert call["function"]["name"] == "search_knowledge"

print("QUERY:", call["function"]["arguments"], flush=True)

messages = payload["messages"]
messages.append(assistant)

evidence = {
    "status": "ok",
    "simulated": True,
    "documents": [
        {
            "id": "TEST-D2",
            "text": (
                "Controlled test evidence for Oracle 19c. "
                "DBA_ROLLBACK_SEGS describes rollback segments. "
                "SEGMENT_NAME: name of the rollback segment. "
                "TABLESPACE_NAME: name of its tablespace. "
                "STATUS: status of the rollback segment."
            )
        },
        {
            "id": "TEST-D3",
            "text": (
                "Controlled test evidence for Oracle 19c. "
                "V$PARAMETER displays initialization parameters. "
                "NAME: parameter name. VALUE: parameter value. "
                "UNDO_MANAGEMENT specifies the undo management "
                "mode. UNDO_TABLESPACE specifies the undo tablespace."
            )
        },
        {
            "id": "TEST-D4",
            "text": (
                "Controlled test evidence for Oracle 19c. "
                "V$ROLLSTAT displays rollback segment statistics. "
                "USN: undo segment number. "
                "STATUS: rollback segment status."
            )
        }
    ]
}

messages.append({
    "role": "tool",
    "tool_call_id": call["id"],
    "name": call["function"]["name"],
    "content": json.dumps(evidence)
})

print("===== TURN 3 =====", flush=True)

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

Path("/tmp/gemma-tool-probe-v4-result.json").write_text(
    json.dumps({
        "previous_trace": "/tmp/gemma-tool-probe-v3b-result.json",
        "request": payload,
        "response": result,
        "seconds": elapsed,
        "fixture": evidence
    }, indent=2, ensure_ascii=False)
)
