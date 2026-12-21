#!/usr/bin/env python3
"""CHAT01-G3/G4/G5/G6/G7/G8: receta reconstruida, por etapas.
Ejecutar en prxsky1, root, después del primer administrador. No escribe SQLite.
Lea README antes. Requiere el bundle privado capturado por capture-chat.sh,
o recuperar manualmente componentes equivalentes de SKYDEV. No publica secretos.
"""
import argparse
import getpass
import hashlib
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime

BASE="http://skynet-chat.pika.com.es:8080"
DB="/opt/open-webui-data/webui.db"
PROMPT_SHA="870786aa0c4d18c39d7e054517e72d523d93fbfebd756cd76875b911d8d255b8"
FILTER_SHA="249b3526ea5e63a313569f44a2ed43aa92517314aba85b3a2beb8f9727ada71e"
TOOL_SHA="4f02792d65bc7aa09f8d180e953e483c6f88cd534a2e5fa81e3da7f77aa82834"
VISION_MODEL="/opt/modelos/lfm/LFM2.5-VL-3B-Q4_K_M.gguf"
CAPS=dict(vision=True,file_upload=True,web_search=False,image_generation=False,
          video_generation=False,code_interpreter=False,terminal=True,citations=True,
          status_updates=True,usage=True,memory=False,builtin_tools=True,file_context=False)
BUILTINS={k:False for k in ("skills","todos","users","chats","knowledge","calendar","models",
                            "tools","automations","notes","memory")}
BUILTINS["visualizations"]=True
OPTIMIZATIONS={"rag.bypass_embedding_and_retrieval":True,"web.search.enable":False,
    "chat.tool_search.enable":False,"chat.programmatic_tool_calling.enable":False,
    "chat.tool_call_labels.enable":False,"code_interpreter.enable":False,
    "image_generation.enable":False,"video_generation.enable":False}
TOOLS=["server:mcp:qmd","server:mcp:donsetch","vision_bridge_tool"]
def sha(s): return hashlib.sha256(s.encode()).hexdigest()
def pct(ct,*args):
    return subprocess.check_output(["pct","exec",str(ct),"--",*args],text=True)
def secret(ct,path,key):
    # No shell expansion, argv never contains credential value.
    rows=pct(ct,"cat",path).splitlines()
    values=[v.split("=",1)[1] for v in rows if v.startswith(key+"=")]
    assert len(values)==1 and len(values[0])==64 and all(c in "0123456789abcdef" for c in values[0])
    return values[0]
def backup(name,obj):
    root=Path("/root/skynet-deployment/chat")
    root.mkdir(mode=0o700,parents=True,exist_ok=True)
    root.chmod(0o700)
    path=root/(name+"-"+datetime.now().strftime("%Y%m%d-%H%M%S-%f")+".json")
    with path.open("x") as f: json.dump(obj,f,ensure_ascii=False,indent=2)
    print("Backup privado:",path)
def lookup(obj,key):
    if key in obj: return obj[key]
    cur=obj
    for part in key.split("."): cur=cur[part]
    return cur
def assign(obj,key,value):
    if key in obj: obj[key]=value;return
    cur=obj
    parts=key.split(".")
    for p in parts[:-1]: cur=cur[p]
    assert parts[-1] in cur, key
    cur[parts[-1]]=value
class Api:
    def __init__(self):
        self.token=None
    def call(self,path,data=None):
        headers={"Content-Type":"application/json"}
        if self.token: headers["Authorization"]="Bearer "+self.token
        req=urllib.request.Request(BASE+path,
            data=None if data is None else json.dumps(data).encode(),headers=headers)
        try:
            with urllib.request.urlopen(req,timeout=120) as r: return json.load(r)
        except urllib.error.HTTPError as ex:
            # Do not log bodies: forms can contain credentials.
            raise RuntimeError(f"HTTP {ex.code}: {path}") from None
    def auth(self):
        email=input("Correo administrador: ")
        password=getpass.getpass("Password administrador: ")
        auth=self.call("/api/v1/auths/signin",{"email":email,"password":password})
        assert auth.get("role")=="admin" and auth.get("token")
        self.token=auth["token"]
        print("AUTH_ADMIN_OK")
    def config(self):
        result=self.call("/api/v1/configs/export")
        return result["config"] if isinstance(result.get("config"),dict) else result
    def install_config(self,cfg):
        self.call("/api/v1/configs/import",{"config":cfg})
        return self.config()
def profile_form(original,prompt,machine):
    return {"id":"skynet","name":"SKYNET","base_model_id":"qwen4-base",
        "params":{"system":prompt},"meta":{**original,"capabilities":CAPS,"builtinTools":BUILTINS,
        "toolIds":TOOLS,"filterIds":["vision_bridge"],"machineId":machine}}
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage",choices=["create-profile","optimize","mcp","machine","vision","profile"])
    parser.add_argument("--bundle",type=Path,help="Bundle privado capturado desde instalación funcional")
    parser.add_argument("--apply",action="store_true")
    args=parser.parse_args()
    if not args.apply: parser.error("requiere --apply")
    assert os.geteuid()==0 and socket.gethostname().split(".")[0]=="prxsky1"
    assert socket.gethostbyname("skynet-chat.pika.com.es")=="192.168.0.164"
    assert "hostname: skynet-chat" in subprocess.check_output(["pct","config","276"],text=True).splitlines()
    os.umask(0o077)
    bundle=None
    if args.stage != "optimize":
        assert args.bundle and args.bundle.is_file()
        assert args.bundle.stat().st_mode & 0o077 == 0,"bundle debe ser privado"
        bundle=json.loads(args.bundle.read_text())
        assert bundle["format"]=="skynet-chat-capture-v1"
        assert sha(bundle["model"]["params"]["system"])==PROMPT_SHA
        assert sha(bundle["filter"]["content"])==FILTER_SHA
        assert sha(bundle["tool"]["content"])==TOOL_SHA
    api=Api()
    api.auth()
    if args.stage=="create-profile":
        models=api.call("/api/models")["data"]
        assert any(m["id"]=="qwen4-base" for m in models)
        assert not any(m["id"]=="skynet" for m in models),"skynet ya existe"
        meta=dict(bundle["model"]["meta"])
        for k in ("toolIds","filterIds","machineId"):meta.pop(k,None)
        meta.update(capabilities={**CAPS,"vision":False,"terminal":False},builtinTools=BUILTINS)
        api.call("/api/v1/models/create",{"id":"skynet","name":"SKYNET","base_model_id":"qwen4-base","params":{},"meta":meta})
        current=api.call("/api/v1/models/model?id=skynet")
        assert current["id"]=="skynet" and current["base_model_id"]=="qwen4-base"
        print("MODEL_CREATE_OK; seleccionar SKYNET por defecto en configuración nativa si procede")
    elif args.stage=="optimize":
        cfg=api.config()
        backup("config-pre-g4",cfg)
        for k,v in OPTIMIZATIONS.items():
            assign(cfg,k,v)
        actual=api.install_config(cfg)
        for k,v in OPTIMIZATIONS.items(): assert lookup(actual,k)==v,k
        print("CHAT01_G4_CONFIG_OK")
    elif args.stage=="mcp":
        cfg=api.config()
        backup("config-pre-g5",cfg)
        from copy import deepcopy
        connections=deepcopy(bundle["connections"])
        assert {x["info"]["id"] for x in connections}=={"qmd","donsetch"} and len(connections)==2
        for line in connections:
            line["headers"]={}
            line["forward_cookies"]=False
            if line["info"]["id"]=="qmd":
                line.update(url="http://skynet-knowledge.pika.com.es:8181/mcp",auth_type="none",key="")
            else:
                line.update(url="http://skynet-agent.pika.com.es:8765/mcp",auth_type="bearer",
                    key=secret(274,"/etc/donsetch/mcp.env","DONSETCH_TRANSPORT__TOKEN"))
        assign(cfg,"tool_server.connections",connections)
        actual=api.install_config(cfg)
        got=lookup(actual,"tool_server.connections")
        assert [(x["info"]["id"],x["url"],x["auth_type"]) for x in got]==[(x["info"]["id"],x["url"],x["auth_type"]) for x in connections]
        print("MCP_CONNECTIONS_CONFIG_OK")
    elif args.stage=="machine":
        # Captured record from a healthy CT276; use current REST key, never MCP key.
        from copy import deepcopy
        machine=deepcopy(bundle["machine"])
        assert machine["url"]=="http://skynet-office.pika.com.es:8000"
        assert machine["server_type"]=="terminal" and machine["auth_type"]=="bearer"
        machine["key"]=secret(271,"/etc/open-terminal/service.env","OPEN_TERMINAL_API_KEY")
        machine["headers"]={}
        machine["forward_cookies"]=False
        before=api.call("/api/v1/configs/machines")
        backup("machines-pre-g6",before)
        assert not before["MACHINE_CONNECTIONS"],"máquinas existentes: no sobrescribir"
        verified=api.call("/api/v1/configs/machines/verify",machine)
        assert verified["status"] is True
        api.call("/api/v1/configs/machines",{"MACHINE_CONNECTIONS":[machine]})
        got=api.call("/api/v1/configs/machines")["MACHINE_CONNECTIONS"]
        assert len(got)==1 and got[0]["id"]==machine["id"] and got[0]["url"]==machine["url"]
        print("OFFICE_MACHINE_CONFIG_OK")
    elif args.stage=="vision":
        # Native OpenAI-compatible connection; preserve main URL, no old DEV connections.
        cfg=api.call("/openai/config")
        backup("openai-pre-g7",cfg)
        urls=cfg["OPENAI_API_BASE_URLS"];keys=cfg["OPENAI_API_KEYS"]
        assert urls==["http://skynet-inference.pika.com.es:8134/v1"] and len(keys)==1
        cfg["OPENAI_API_BASE_URLS"]=urls+["http://skynet-media.pika.com.es:8080/v1"]
        cfg["OPENAI_API_KEYS"]=keys+["skynet-local"]
        api.call("/openai/config/update",cfg)
        assert api.call("/openai/config")["OPENAI_API_BASE_URLS"]==cfg["OPENAI_API_BASE_URLS"]
        for route,obj in (("functions",bundle["filter"]),("tools",bundle["tool"])):
            ident=obj["id"]
            form={k:obj[k] for k in ("id","name","content","meta")}
            api.call("/api/v1/"+route+"/create",form)
            api.call("/api/v1/"+route+"/id/"+ident+"/valves/update",obj["valves"])
            print(ident,"IMPORT_AND_VALVES_OK")
        # No global filter enable here; profile stage verifies stored hashes and activates it.
    elif args.stage=="profile":
        # Requires G6/G7 already installed through native APIs/UI. Do not silently
        # enable a global filter or invent a new machine identity.
        assert any(m["id"]=="qwen4-base" for m in api.call("/api/models")["data"])
        query="?id=skynet"
        current=api.call("/api/v1/models/model"+query)
        backup("profile-pre-g8",current)
        code=pct(276,"/opt/open-webui-venv/bin/python","-c",
          "import sqlite3,json;d=sqlite3.connect('file:"+DB+"?mode=ro',uri=True);"
          "print(json.dumps([d.execute('SELECT content,is_active,is_global FROM function WHERE id=?',('vision_bridge',)).fetchone(),"
          "d.execute('SELECT content,is_active FROM tool WHERE id=?',('vision_bridge_tool',)).fetchone()]))")
        f,t=json.loads(code)
        assert f and t and sha(f[0])==FILTER_SHA and sha(t[0])==TOOL_SHA
        assert not f[2] and t[1],"filter global o herramienta desactivada"
        if not f[1]:
            api.call("/api/v1/functions/id/vision_bridge/toggle",{})
        machines=api.call("/api/v1/configs/machines")
        machine=next(x for x in machines["MACHINE_CONNECTIONS"] if x.get("name")=="Skynet Office" and x.get("url")=="http://skynet-office.pika.com.es:8000")
        assert machine["server_type"]=="terminal"
        payload=profile_form(current.get("meta") or {},bundle["model"]["params"]["system"],machine["id"])
        api.call("/api/v1/models/model/update"+query,payload)
        result=api.call("/api/v1/models/model"+query)
        assert sha(result["params"]["system"])==PROMPT_SHA
        for k in ("capabilities","builtinTools","toolIds","filterIds","machineId"):
            assert result["meta"][k]==payload["meta"][k],k
        assert result["base_model_id"]=="qwen4-base"
        print("PROFILE_PERSISTENCE_OK")
    assert api.call("/health")["status"] is True
if __name__=="__main__":
    try: main()
    except Exception as exc:
        # Failure type and safe route only; do not emit response body or object values.
        if isinstance(exc,RuntimeError): print(str(exc),file=sys.stderr)
        else: print("STOP:",type(exc).__name__,"— revisar etapa y backup privado; no reintentar a ciegas",file=sys.stderr)
        sys.exit(1)
