#!/usr/bin/env python3
"""Generate T06/T07/T08 from the already-tested T05B runner."""
from pathlib import Path
import py_compile

source = Path("bench-T05B.py").read_text()
start = source.index("profiles = {}")
end = source.index("for p in profiles.values():", start)
anchor = '                result["vram_final"] = gpu_memory()'
assert source.count(anchor) == 1

common = {
    "--cache-type-k": "f16", "--cache-type-v": "q8_0",
    "--moe-cache-cpu-share": 0, "--spec-type": "draft-mtp",
    "--spec-draft-n-max": 2, "--spec-draft-p-min": 0,
    "--spec-draft-sampling": "greedy", "--batch-size": 2048,
    "--ubatch-size": 2048, "--moe-cache-mib": 8704,
    "--cache-ram": 8192, "--reasoning-budget": -1,
}

phases = {
    "T06": {f"RAM{n:02d}": {"--cache-ram": n*1024} for n in (8,16,32)},
    "T07": {f"R{n}": {"--reasoning-budget": n} for n in (512,1024,2048,4096,-1)},
    "T08": {
        "REF": {"--moe-cache-mib": 9728, "--ubatch-size": 512},
        "B01": {"--moe-cache-mib": 9728, "--ubatch-size": 1024},
        "B04": {"--moe-cache-mib": 9216, "--ubatch-size": 1024},
        "B07": {},
        "B06": {"--moe-cache-mib": 9216},
    },
}

extra = '''
import re
import time
import urllib.request

result["extra"] = {}

def probe(label, messages, **kwargs):
    print("EXTRA", label, flush=True)
    t0 = time.monotonic()
    response = chat(messages, **kwargs)
    m = metrics(response)
    m["wall_seconds"] = round(time.monotonic() - t0, 3)
    m["message"] = response["choices"][0]["message"]
    result["extra"][label] = m
    print(label, m, flush=True)
    return response

def answer(response):
    return response["choices"][0]["message"].get("content") or ""

def token_count(value):
    req = urllib.request.Request(
        "http://127.0.0.1:18080/tokenize",
        data=json.dumps({"content": value}).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=60) as f:
        return len(json.load(f)["tokens"])

def log_text(label, n):
    rows = [f"{label} registro {i:05d}: servicio operativo, latencia normal, sin incidencias." for i in range(n)]
    rows[3] = "INC-48291: ORA-01552"
    rows[n//2] = "INC-73926: pveproxy detenido"
    rows[-4] = "INC-91638: ZFS degradado"
    return "Conversacion " + label + chr(10) + chr(10).join(rows) + chr(10) + "Extrae las tres incidencias con identificador y descripcion, una por linea. No inventes."

def make_log(label, target):
    sample = token_count(log_text(label, 1000))
    n = max(10, int(1000*target/sample))
    value = log_text(label, n)
    count = token_count(value)
    while count > target:
        n = max(10, int(n*target/count)-4)
        value = log_text(label, n)
        count = token_count(value)
    return [{"role": "user", "content": value}], count

def evidence_check(response):
    lines = answer(response).casefold().splitlines()
    pairs = [("inc-48291","ora-01552"), ("inc-73926","pveproxy"), ("inc-91638","zfs")]
    return all(any(a in line and b in line for line in lines) for a,b in pairs) and response["choices"][0]["finish_reason"] == "stop"

if PHASE == "T06":
    contexts = {k: make_log(k, 27000)[0] for k in ("A","B","C")}
    for label, key in (("A1","A"),("A2","A"),("B1","B"),("C1","C"),("A3","A")):
        rr = probe(label, contexts[key], cache_prompt=True, max_tokens=2048)
        result["extra"][label]["evidence_ok"] = evidence_check(rr)

elif PHASE == "T07":
    cases = [
        ("MATH", "A tarda 0.6 s en iniciar y genera 50 tokens/s. B tarda 3 s y genera 100 tokens/s. Calcula el punto de igualdad y cual es mas rapido para 100 y 1000 tokens.", ("240",)),
        ("DOCS", "Expediente 418: 48 unidades iniciales. Retenidas 12. Despues se liberan 4. Documento de expediente 481 ordena 60 unidades, pero no corresponde. Indica unidades enviadas y retenidas, y por que se ignora 481.", ("40","8","481")),
        ("DIAG", "Oracle 19c: ORA-01552 en SYSAUDIT. No tienes acceso a la base ni documentacion. Separa hechos e hipotesis y propone solo comprobaciones de lectura. No afirmes causa confirmada.", ("ora-01552",)),
    ]
    for label, prompt, expected in cases:
        rr = probe(label, [{"role":"user","content":prompt}], max_tokens=8192, cache_prompt=False)
        result["extra"][label]["markers_ok"] = all(x in answer(rr).casefold() for x in expected)

elif PHASE == "T08":
    for label, size in (("CTX32", 31500), ("CTX60", 60000)):
        msgs, count = make_log(label, size)
        rr = probe(label, msgs, max_tokens=2048, cache_prompt=True)
        result["extra"][label]["raw_input_tokens"] = count
        result["extra"][label]["evidence_ok"] = evidence_check(rr)
        if rr["choices"][0]["finish_reason"] == "stop":
            follow = msgs + [{"role":"assistant","content":answer(rr)}, {"role":"user","content":"Devuelve solo el identificador de la incidencia de ZFS."}]
            rr2 = probe(label+"_FOLLOW", follow, max_tokens=1024, cache_prompt=True)
            result["extra"][label+"_FOLLOW"]["follow_ok"] = "INC-91638" in answer(rr2).upper() and rr2["choices"][0]["finish_reason"] == "stop"
    tools = [{"type":"function","function":{"name":"get_service_status","description":"Consulta simulada de servicio","parameters":{"type":"object","properties":{"service":{"type":"string"}},"required":["service"]}}}]
    msgs = [{"role":"user","content":"Usa get_service_status para comprobar pveproxy. No inventes el resultado."}]
    rr = probe("TOOL_CALL", msgs, tools=tools, tool_choice="auto", max_tokens=2048)
    msg = rr["choices"][0]["message"]
    calls = msg.get("tool_calls") or []
    ok = False
    if len(calls) == 1:
        call = calls[0]
        try:
            ok = rr["choices"][0]["finish_reason"] == "tool_calls" and call["function"]["name"] == "get_service_status" and json.loads(call["function"]["arguments"]).get("service") == "pveproxy"
        except (KeyError, ValueError, TypeError):
            pass
    result["extra"]["TOOL_CALL"]["tool_ok"] = ok
    if ok:
        assistant = {"role":"assistant","content":msg.get("content"),"tool_calls":calls}
        follow = msgs + [assistant, {"role":"tool","tool_call_id":call["id"],"content":json.dumps({"service":"pveproxy","status":"active","pid":12345})}]
        rr2 = probe("TOOL_RESULT", follow, tools=tools, max_tokens=2048)
        value = answer(rr2).casefold()
        result["extra"]["TOOL_RESULT"]["tool_ok"] = "12345" in value and "activo" in value and "inactivo" not in value and rr2["choices"][0]["finish_reason"] == "stop"
'''

for phase, variants in phases.items():
    header = "profiles = {}\nbase = modify(original, " + repr(common) + ")\n"
    for name, changes in variants.items():
        header += "profiles[" + repr(name) + "] = {'args': modify(base, " + repr(changes) + "), 'graph': '0'}\n"
    generated = source[:start] + header + "\n" + source[end:]
    block = extra.replace("PHASE ==", repr(phase) + " ==")
    generated = generated.replace(anchor, "".join("                "+line+"\n" if line.strip() else "\n" for line in block.splitlines()) + anchor)
    generated = generated.replace("T05B", phase)
    path = Path("bench-"+phase+".py")
    if path.exists():
        path = Path("bench-"+phase+"-night.py")
    path.write_text(generated)
    py_compile.compile(str(path), doraise=True)
    print(path, flush=True)
