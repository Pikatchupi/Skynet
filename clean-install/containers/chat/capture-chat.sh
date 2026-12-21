#!/usr/bin/env bash
# Captura recuperación PRIVADA de instalación funcional (no subir el bundle a Git).
# No copia usuarios, conversaciones ni claves de base de datos. Solo lee CT276.
set -Eeuo pipefail
[[ $(hostname -s) == prxsky1 ]]
pct config 276 | grep -Fx 'hostname: skynet-chat'
umask 077
DIR=/root/skynet-deployment/chat
install -d -m 0700 "$DIR"
DEST="$DIR/capture-$(date +%Y%m%d-%H%M%S).json"
TMP=$(mktemp "$DIR/.capture.XXXXXX")
trap 'rm -f "$TMP"' EXIT
pct exec 276 -- /opt/open-webui-venv/bin/python - <<'PY' > "$TMP"
import json,sqlite3,hashlib
db=sqlite3.connect("file:/opt/open-webui-data/webui.db?mode=ro",uri=True)
db.row_factory=sqlite3.Row
def one(table,id,fields):
    r=db.execute("SELECT "+",".join(fields)+" FROM "+table+" WHERE id=?",(id,)).fetchone()
    assert r is not None,table
    return dict(r)
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
m=one("model","skynet",["id","name","base_model_id","params","meta","is_active"])
for k in ["params","meta"]:m[k]=json.loads(m[k] or "{}")
assert m["base_model_id"]=="qwen4-base"
assert digest(m["params"]["system"])=="870786aa0c4d18c39d7e054517e72d523d93fbfebd756cd76875b911d8d255b8"
assert set(m["params"])=={"system"}
f=one("function","vision_bridge",["id","name","type","content","meta","valves","is_active","is_global"])
t=one("tool","vision_bridge_tool",["id","name","content","meta","valves","is_active"])
assert digest(f["content"])=="249b3526ea5e63a313569f44a2ed43aa92517314aba85b3a2beb8f9727ada71e"
assert digest(t["content"])=="4f02792d65bc7aa09f8d180e953e483c6f88cd534a2e5fa81e3da7f77aa82834"
assert f["is_active"] and not f["is_global"] and t["is_active"]
for obj in (f,t):
    for k in ("meta","valves"):obj[k]=json.loads(obj[k] or "{}")
row=db.execute("SELECT value FROM config WHERE key='tool_server.connections'").fetchone()
assert row is not None
cs=json.loads(row[0])
assert len(cs)==2 and {c["info"]["id"] for c in cs}=={"qmd","donsetch"}
for c in cs:
    c["key"]=""
    c["headers"]={}
    c["forward_cookies"]=False
# Find machine record in config without storing unrelated config or keys.
mid=m["meta"]["machineId"]
found=[]
def walk(x):
    if isinstance(x,dict):
        if x.get("id")==mid and x.get("url")=="http://skynet-office.pika.com.es:8000":found.append(x)
        else:
            for v in x.values():walk(v)
    elif isinstance(x,list):
        for v in x:walk(v)
for value, in db.execute("SELECT value FROM config"):
    try:walk(json.loads(value))
    except (ValueError,TypeError):pass
assert len(found)==1,"machine no localizada de manera inequívoca; usar export nativo privado"
machine=found[0]
machine["key"]=""
machine["headers"]={}
machine["forward_cookies"]=False
print(json.dumps({"format":"skynet-chat-capture-v1","model":m,"filter":f,"tool":t,"connections":cs,"machine":machine},ensure_ascii=False,indent=2))
PY
test -s "$TMP"
chmod 0600 "$TMP"
mv "$TMP" "$DEST"
trap - EXIT
echo "CAPTURE_PRIVATE_OK $DEST"
echo "No subir automáticamente a Git; guardar copia privada fuera del host y revisar el contenido antes de compartir."
