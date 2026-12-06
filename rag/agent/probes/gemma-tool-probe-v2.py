import json
import time
from pathlib import Path

# Reutilizar la configuracion de A01 sin repetir
# la primera llamada de inferencia.
source = Path("/tmp/gemma-tool-probe-v1.py").read_text()
marker = 'print("MODEL:", model, flush=True)'

assert marker in source
exec(source.split(marker, 1)[0])

previous = json.loads(
    Path("/tmp/gemma-tool-probe-v1-result.json").read_text()
)

choice = previous["choices"][0]
assistant = choice["message"]

assert choice["finish_reason"] == "tool_calls"
assert len(assistant["tool_calls"]) == 1

call = assistant["tool_calls"][0]
assert call["function"]["name"] == "search_knowledge"

# Evidencia controlada y simulada.
# No se consulta Haystack ni Internet.
evidence = {
    "status": "ok",
    "simulated": True,
    "documents": [
        {
            "id": "TEST-D1",
            "product": "Oracle Database",
            "version": "19c",
            "code": "ORA-01552",
            "text": (
                "Cannot use system rollback segment "
                "for non-system tablespace. "
                "An attempt was made to use the SYSTEM "
                "rollback segment to access a non-SYSTEM "
                "tablespace."
            )
        }
    ]
}

messages.append(assistant)

messages.append({
    "role": "tool",
    "tool_call_id": call["id"],
    "name": call["function"]["name"],
    "content": json.dumps(evidence)
})

payload["messages"] = messages

print("TEST: A02 native tool response", flush=True)
print("TOOL_CALL_ID:", call["id"], flush=True)
print("EVIDENCE:", json.dumps(evidence), flush=True)

start = time.perf_counter()

result = request("/v1/chat/completions", payload)

elapsed = time.perf_counter() - start

print(json.dumps(result, indent=2, ensure_ascii=False))

choice = result["choices"][0]
message = choice["message"]

print("\n===== VALIDATION =====")
print("SECONDS:", round(elapsed, 2))
print("FINISH_REASON:", choice.get("finish_reason"))
print("TOOL_CALLS:", len(message.get("tool_calls") or []))
print("ANSWER:", message.get("content"))

print(
    "PROTOCOL:",
    "PASS" if (
        choice.get("finish_reason") == "stop"
        and message.get("content")
        and not message.get("tool_calls")
    ) else "REVIEW"
)

print("CONTENT: pending manual validation")

Path("/tmp/gemma-tool-probe-v2-result.json").write_text(
    json.dumps({
        "request": payload,
        "response": result,
        "seconds": elapsed,
        "fixture": evidence
    }, indent=2, ensure_ascii=False)
)
