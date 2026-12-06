import json
import time
import urllib.request
import urllib.error

LLM = "http://192.168.0.164:8080"

def request(path, body=None):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(
        LLM + path,
        data=data,
        headers={"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        print("HTTP ERROR:", e.code)
        print(e.read().decode())
        raise

model = request("/v1/models")["data"][0]["id"]

tools = [
    {
        "type": "function",
        "function": {
            "name": "search_knowledge",
            "description": (
                "Busca informacion tecnica en la "
                "documentacion oficial local."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Consulta de busqueda"
                    }
                },
                "required": ["query"]
            }
        }
    }
]

messages = [
    {
        "role": "system",
        "content": (
            "Eres un asistente tecnico. Utiliza las "
            "herramientas disponibles cuando necesites "
            "consultar documentacion. No inventes "
            "informacion ni resultados de herramientas."
        )
    },
    {
        "role": "user",
        "content": (
            "Consulta la documentacion oficial local "
            "y dime que significa el error ORA-01552 "
            "en Oracle 19c."
        )
    }
]

payload = {
    "model": model,
    "messages": messages,
    "tools": tools,
    "tool_choice": "auto",
    "max_tokens": 4096,
    "stream": False
}

print("MODEL:", model, flush=True)
print("TEST: native tool calling", flush=True)

start = time.perf_counter()
result = request("/v1/chat/completions", payload)

print("SECONDS:", round(time.perf_counter() - start, 2))
print(json.dumps(result, indent=2, ensure_ascii=False))

choice = result["choices"][0]
message = choice["message"]
calls = message.get("tool_calls") or []

print("\n===== VALIDATION =====")
print("FINISH_REASON:", choice.get("finish_reason"))
print("TOOL_CALLS:", len(calls))

valid = False

for call in calls:
    function = call.get("function", {})
    args = function.get("arguments", {})

    if isinstance(args, str):
        try:
            args = json.loads(args)
        except json.JSONDecodeError:
            print("INVALID ARGUMENTS:", args)
            continue

    print("FUNCTION:", function.get("name"))
    print("ARGUMENTS:", args)

    if not isinstance(args, dict):
        continue

    query = args.get("query", "")

    if (
        function.get("name") == "search_knowledge"
        and isinstance(query, str)
        and "ORA-01552" in query
    ):
        valid = True

print("RESULT:", "PASS" if valid else "FAIL")

with open("/tmp/gemma-tool-probe-v1-result.json", "w") as f:
    json.dump(result, f, indent=2, ensure_ascii=False)
