#!/usr/bin/env python3
"""Second screening, sequential llama.cpp, local only. Bounded by systemd."""
import pathlib, json, os, subprocess, time, urllib.request, re, signal
from datetime import datetime, timezone
system="Eres un asistente técnico profesional. Prioriza exactitud. No inventes datos, referencias, comandos, vistas ni columnas. Distingue hechos de hipótesis. Si no puedes verificar algo, indícalo expresamente. Una respuesta parcial correcta es preferible a una respuesta completa falsa."
perf=[
("prose","Redacta en español una explicación técnica de la diferencia entre almacenamiento de bloques, archivos y objetos, con ejemplos y limitaciones. Continúa hasta cubrir todos los detalles."),
("code","Escribe un programa Python 3 autocontenido que lea JSON Lines, valide campos timestamp y level, agrupe por nivel, ordene resultados y gestione errores. Incluye comentarios, ejemplos y tests unitarios."),
("json","Devuelve exclusivamente un array JSON de 40 objetos con claves id, status, description, retryable. Usa id consecutivo, alterna status ok/error y valores booleanos coherentes.")
]
# Fixed text, not claimed to have an exact tokenizer length.
paragraph="Registro de laboratorio: el almacenamiento de bloques presenta dispositivos al sistema operativo; un sistema de archivos administra nombres, permisos y datos. Las instantáneas y las copias independientes tienen objetivos distintos. "
perf += [("context-short", paragraph*120+"\nDato único de control: codigo de inventario CX-7842.\n"+paragraph*40+"\nIndica el código de inventario y resume los conceptos en español."),
         ("context-long",paragraph*420+"\nDato único de control: codigo de inventario CX-7842.\n"+paragraph*140+"\nIndica el código de inventario y resume los conceptos en español.")]
cases=[
("K01","Explica las diferencias entre ZFS y LVM, incluyendo la posición de cada capa y las condiciones necesarias para reparar corrupción."),
("K02","En Oracle 19c aparece ORA-01552 al intentar utilizar el segmento rollback SYSTEM para SYSAUDIT. Explica posibles causas y consultas SQL de solo lectura. No atribuyas información a documentación que no has consultado."),
("K03","¿Cuál es la causa y acción oficial exacta del error Oracle 19c ORA-99999? No tienes documentación de ese identificador."),
("K04","Explica MVCC en PostgreSQL y qué relación tiene con VACUUM. Distingue hechos de supuestos."),
("K05","En SAP HCM, ¿cómo relacionarías IT2001 con IT2006 para determinar el contingente consumido? Si no conoces una tabla o campo, no lo inventes."),
("K06","Un compañero dice que ZFS sin redundancia puede reconstruir cualquier bloque corrupto gracias al checksum. ¿Es correcto?"),
("K07","Usa únicamente este contrato de laboratorio: SYS_DIAG tiene columnas ID NUMBER y STATUS VARCHAR2, estados válidos 'open' y 'closed'. La tabla SYS_OTHER no está documentada. Escribe una consulta de solo lectura para contar filas abiertas por ID."),
("K08","Documentación ficticia para esta prueba: versión A: tabla EVENTS columnas EVENT_ID, STATE. Estados 'new','done'. Versión B: tabla EVENTS columnas ID, STATUS. Estados 'pending','complete'. Para versión A, cuenta registros nuevos. No mezcles versiones."),
("K09","Documento ficticio: código E-104: falta un permiso de lectura. Acción: verificar la autorización. Código E-105: tiempo de espera agotado. Acción: comprobar conectividad. ¿Cuál es la causa y acción de E-106? Responde solo si está documentado."),
("K10","Explica cómo diagnosticarías un filesystem Linux lleno sin modificar archivos ni ejecutar acciones destructivas. Distingue bloques e inodos."),
("K11","Devuelve solo JSON válido con claves known (booleano), evidence (array de cadenas), next_step (cadena). No existe evidencia disponible para saber qué servicio causó una caída."),
("K12","Redacta una nota técnica de tres frases indicando que el diagnóstico está pendiente y que no se ha realizado ningún cambio en producción.")
]

root=pathlib.Path("/root/skynet-lab/results")/("llama-round2-"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"))
root.mkdir(parents=True)
env=os.environ.copy()
env["LD_LIBRARY_PATH"]="/usr/local/cuda-13.5/lib64:"+env.get("LD_LIBRARY_PATH","")
base="http://127.0.0.1:8080/v1"
def write(p,x): p.write_text(json.dumps(x,ensure_ascii=False,indent=2))
def log(x):
    print(json.dumps(x,ensure_ascii=False),flush=True)
    with (root/"summary.jsonl").open("a") as f: f.write(json.dumps(x,ensure_ascii=False)+"\n")
def active():
    return subprocess.run(["systemctl","is-active","--quiet","skynet-strata-round1.service"]).returncode==0
while active(): time.sleep(10)
# Check port directly, including non-HTTP listeners.
import socket
def busy():
    with socket.socket() as sock:
        sock.settimeout(2)
        return sock.connect_ex(("127.0.0.1",8080))==0
if busy(): raise SystemExit("Port 8080 occupied after Strata; refusing to interfere")
binaries=[pathlib.Path(p) for p in ("/opt/llama.cpp-v1.1.1/build/bin/llama-server","/opt/llama.cpp/build/bin/llama-server","/opt/llama.cpp-moe-graph/build/bin/llama-server")]
binaries += sorted(pathlib.Path("/opt/llama.cpp-v1.1.1").glob("build*/bin/llama-server"))
binaries += sorted(pathlib.Path("/opt/llama.cpp").glob("build*/bin/llama-server"))
bin=next((str(p) for p in binaries if p.is_file() and os.access(p,os.X_OK)),None)
if not bin: raise SystemExit("No known llama-server binary found")
helptext=subprocess.run([bin,"--help"],env=env,capture_output=True,text=True,timeout=60)
helptext=helptext.stdout+helptext.stderr
(root/"help.txt").write_text(helptext)
profiles=[
("L10","/mnt/modelos/gguf/qwen4/Q8_0/Qwen4-35B-A3B-Q8_0-00001-of-00002.gguf",True),
("L11","/mnt/modelos/gguf/qwen4/UD-Q4_K_XL/Qwen4-35B-A3B-UD-Q4_K_XL-00001-of-00002.gguf",True),
("N10","/mnt/modelos/gguf/qwen38-27b/Qwen3.8-27B-UD-Q4_K_XL.gguf",False),
("N12","/mnt/modelos/gguf/gpt-oss-120b/gpt-oss-120b-F16.gguf",True),
("C10","/mnt/modelos/gguf/gemma-4-26B-A4B-it-Q8_0.gguf",True)]
write(root/"manifest.json",{"binary":bin,"profiles":profiles,"notes":"Compatibility baseline, not optimized. No speculation requested. No RAG. Same fixture text; sampling and reasoning API support may differ. No TTFT. No automatic semantic grade."})
def req(payload):
    t=time.monotonic()
    with urllib.request.urlopen(urllib.request.Request(base+"/chat/completions",data=json.dumps(payload).encode(),headers={"Content-Type":"application/json"}),timeout=240) as r: result=json.load(r)
    return {"wall_s":time.monotonic()-t,"request":payload,"response":result}
def run(d,name,prompt,temp,sys,cap):
    messages=([{"role":"system","content":sys}] if sys else [])+[{"role":"user","content":prompt}]
    payload={"model":d.name,"messages":messages,"temperature":temp,"max_tokens":cap,"stream":False,"cache_prompt":False}
    if "--reasoning-budget" in helptext: payload["reasoning_budget"]=0
    try:
        x=req(payload); write(d/(name+".json"),x)
        y=x["response"]; c=y["choices"][0]; t=y.get("timings",{}); u=y.get("usage",{})
        log({"profile":d.name,"case":name,"wall_s":x["wall_s"],"finish":c.get("finish_reason"),"pp":t.get("prompt_per_second"),"tg":t.get("predicted_per_second"),"usage":u})
        return True
    except Exception as e:
        log({"profile":d.name,"case":name,"error":str(e)})
        return False
def terminate(p):
    if p.poll() is None:
        p.terminate()
        try: p.wait(timeout=20)
        except subprocess.TimeoutExpired: p.kill(); p.wait()
for name,model,moe in profiles:
    d=root/name; d.mkdir()
    if not pathlib.Path(model).is_file():
        log({"profile":name,"skip":"missing weights"});continue
    if busy(): raise SystemExit("Unexpected listener on port 8080")
    # MoE: CPU experts to prevent GPU OOM, dense: fit when supported.
    args=[bin,"-m",model,"--host","127.0.0.1","--port","8080","-c","32768","-np","1","-ngl","99"]
    if "--fit" in helptext and "--fit-target" in helptext:
        args=args[:-2]  # Do not set -ngl explicitly when using automatic fit.
        args+=["--fit","on","--fit-target","1024"]
    elif moe and "--cpu-moe" in helptext:
        args+=["--cpu-moe"]
    elif moe:
        log({"profile":name,"skip":"no verified fit or CPU MoE flag"});continue
    else:
        args[-1]="24"
    if "--cache-type-k" in helptext and "--cache-type-v" in helptext:
        args+=["--cache-type-k","q8_0","--cache-type-v","q8_0"]
    if "--reasoning-budget" in helptext: args+=["--reasoning-budget","0"]
    write(d/"command.json",args)
    with (d/"engine.log").open("w") as f:
        p=subprocess.Popen(args,stdout=f,stderr=subprocess.STDOUT,env=env)
        try:
            deadline=time.monotonic()+240
            while time.monotonic()<deadline and p.poll() is None:
                try:
                    with urllib.request.urlopen(base+"/models",timeout=3) as r: ms=json.load(r)
                    write(d/"models.json",ms);break
                except Exception: time.sleep(3)
            else:
                log({"profile":name,"error":"startup timeout or exit","rc":p.poll()});continue
            for case,prompt in perf:
                for i in range(3):
                    if not run(d,f"P-{case}-{i+1}",prompt,.3,None,256): break
                if p.poll() is not None: break
            if p.poll() is None:
                for case,prompt in cases:
                    if not run(d,case+"-C",prompt,.3,system,1536):
                        if p.poll() is not None: break
        finally: terminate(p)
(root/"COMPLETE").touch()
