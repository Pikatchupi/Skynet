#!/usr/bin/env python3
"""Sequential local Strata screening. No RAG, no real tools, no auto-grading."""
import argparse, json, os, pathlib, subprocess, time, urllib.request, traceback, statistics
from datetime import datetime, timezone

P=argparse.ArgumentParser()
P.add_argument("--profiles",default="N11,S11,S10")
P.add_argument("--repeats",type=int,default=3)
P.add_argument("--out",default="/root/skynet-lab/results")
A=P.parse_args()
profiles=A.profiles.split(",")
if not set(profiles)<= {"N11","S11","S10","S11-OFF","S11-64K","N11-OFF","S11-TUNE","N11-TUNE"} or A.repeats<1:
    P.error("unknown profile or repeats")
root=pathlib.Path(A.out)/("strata-round1-"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"))
root.mkdir(parents=True,exist_ok=False)
env=os.environ.copy()
env["PATH"]="/root/.local/bin:/usr/local/bin:/usr/bin:/bin:"+env.get("PATH","")
env["LD_LIBRARY_PATH"]="/usr/local/cuda-13.5/lib64:"+env.get("LD_LIBRARY_PATH","")
cli="/root/.local/bin/strata"
base="http://127.0.0.1:8080/v1"
model_ids={"S10":"qwen4-35b-a3b-custom-qwen4-ud-q4-s10","S11":"qwen4-35b-a3b-gsq-rco-iq3_xxs","N11":"qwen3.8-flash-next-iq3_xxs"}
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
def save(p,obj):
    p.write_text(json.dumps(obj,ensure_ascii=False,indent=2))
def cmd(args,path,timeout=900):
    with path.open("w") as f:
        return subprocess.run(args,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=timeout).returncode
def models():
    with urllib.request.urlopen(base+"/models",timeout=10) as r:
        return json.load(r)["data"]
def request(payload):
    req=urllib.request.Request(base+"/chat/completions",data=json.dumps(payload).encode(),headers={"Content-Type":"application/json"})
    start=time.monotonic()
    with urllib.request.urlopen(req,timeout=600) as r:
        obj=json.load(r)
    return {"wall_s":time.monotonic()-start,"request":payload,"response":obj}
def run_case(d,name,model,prompt,effort="off",temp=.3,sys=None,cap=1024,tools=None,extra=None):
    messages=([{"role":"system","content":sys}] if sys else [])+[{"role":"user","content":prompt}]
    if extra: messages=extra
    payload={"model":model,"messages":messages,"reasoning_effort":effort,"temperature":temp,"max_tokens":cap,"stream":False}
    if tools: payload["tools"]=tools
    try:
        x=request(payload); save(d/(name+".json"),x)
        y=x["response"]; c=y["choices"][0]; t=y.get("timings",{}); u=y.get("usage",{})
        row={"profile":d.name,"case":name,"wall_s":round(x["wall_s"],3),"finish":c.get("finish_reason"),"pp":t.get("prompt_per_second"),"tg":t.get("predicted_per_second"),"prompt_tokens":u.get("prompt_tokens"),"completion_tokens":u.get("completion_tokens"),"cached":u.get("prompt_tokens_details",{}).get("cached_tokens"),"reasoning":u.get("completion_tokens_details",{}).get("reasoning_tokens"),"draft_n":t.get("draft_n"),"draft_accepted":t.get("draft_n_accepted"),"content_present":bool(c.get("message",{}).get("content"))}
    except Exception as e:
        row={"profile":d.name,"case":name,"error":str(e)}
        save(d/(name+".error.json"),row)
    with (root/"summary.jsonl").open("a") as f: f.write(json.dumps(row)+"\n")
    print(json.dumps(row),flush=True)
    return row
def stop(d,profile):
    return cmd([cli,"launch","--stop","--preset",profile],d/("stop-"+profile+".log"),120)
def activate(profile,d):
    original=profile.split("-")[0]
    options=[]
    if profile.endswith("-OFF"): options=["--mtp","off","--drafting","off"]
    if profile.endswith("-64K"): options=["--context","64k"]
    if profile.endswith("-TUNE"): options=["--tune","thorough","--retune"]
    try: current=models()
    except Exception: current=[]
    if profile==original and any(m.get("id")==model_ids[original] for m in current):
        # Only the initial N11 can be reused; later profiles always restart.
        if profile=="N11" and not options and not (root/"started").exists():
            (root/"started").touch()
            return model_ids[original]
    for p in ("N11","S11","S10"):
        stop(d,p)
    # Do not stop or kill unknown servers.
    try: current=models()
    except Exception: current=[]
    if current: raise RuntimeError("port 8080 still serving; refusing to replace unknown process")
    rc=cmd([cli,"launch","--preset",original,*options,"--no-tui","--yes"],d/"launch.log",1800)
    if rc: raise RuntimeError("launch failed: "+str(rc))
    deadline=time.monotonic()+180
    while time.monotonic()<deadline:
        try:
            found=models()
            if any(m.get("id")==model_ids[original] for m in found):
                (root/"started").touch()
                return model_ids[original]
        except Exception: pass
        time.sleep(3)
    raise RuntimeError("expected model not ready")
save(root/"manifest.json",{"profiles":profiles,"repeats":A.repeats,"timestamp":datetime.now(timezone.utc).isoformat(),"notes":"Screening only. No grading. Performance is non-streaming; TTFT not measured. Context texts fixed but actual token lengths depend on tokenizer. Repetitions may be cached; distinguish via cached counts. No RAG, no real external tool."})
for profile in profiles:
    d=root/profile; d.mkdir()
    original=profile.split("-")[0]
    try:
        model=activate(profile,d)
        save(d/"models.json",models())
        cmd(["/usr/local/bin/nvidia-smi"],d/"gpu-before.log",30)
        cmd(["free","-h"],d/"memory-before.log",30)
        for name,prompt in perf:
            for i in range(A.repeats):
                row=run_case(d,f"P-{name}-{i+1}",model,prompt,cap=256)
                if "error" in row: break
        # Compare system prompt alone (A vs B), then temperature (B vs C).
        # No claim these are official defaults. Explicitly test same settings.
        if profile in ("N11","S11","S10"):
            for name,prompt in cases:
                for label,sys,temp in (("A",None,1.0),("B",system,1.0),("C",system,.3)):
                    run_case(d,f"{name}-{label}",model,prompt,effort="off",temp=temp,sys=sys,cap=1536)
            # Controlled evidence in context, fresh follow-up.
            for label,effort in (("off","off"),("low","low")):
                run_case(d,"R-"+label,model,cases[1][1],effort=effort,sys=system,cap=4096)
        cmd(["/usr/local/bin/nvidia-smi"],d/"gpu-after.log",30)
        cmd(["free","-h"],d/"memory-after.log",30)
    except Exception:
        (d/"profile-error.log").write_text(traceback.format_exc())
        print("PROFILE ERROR",profile,flush=True)
    finally:
        log=pathlib.Path("/root/.local/state/strata/launch")/(original.lower()+".engine.log")
        if log.exists(): (d/"engine.log").write_bytes(log.read_bytes())
        try: stop(d,original)
        except Exception: pass
(root/"COMPLETE").write_text("Screen finished; inspect summary.jsonl and profile errors. Not a certification.\n")
print("COMPLETE",root,flush=True)
