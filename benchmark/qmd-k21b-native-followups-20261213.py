#!/usr/bin/env python3
"""K21-B: full-library Hermes acceptance screen, K16-A-derived.
Run on prxsky1; one B15-D load, same K14-A guidance and K13-H isolated patch.
Four native resumed turns from two K21-A sessions, local QMD only. Prior archive retained; live benchmark session history extended.
Preserve original corpus and QMD; restore Hermes research config; audit answers.
"""
import json
import os
from pathlib import Path
import signal
import subprocess as sp
import sys
import tempfile

REPO = "/opt/skynet-repo"
K11 = "d9bb4b780dbf171bc9e15f4a04e86ec2199c0338:benchmark/local-knowledge-k11-20261213.py"
K13H = "91d7c0179c987cfe7341017510ff05212e66123a:benchmark/qmd-k13h-quoted-passages-20261213.py"
PY = "/root/.hermes/installs/8a4017c4cabfe15f/environments/eb6de8d117064886b83d4e0383aee102/venv/bin/python3.14"
PARENT = "/opt/skynet-qmd-lab-v1/app/node_modules/@tobilu"
ORIGINAL = PARENT + "/qmd/dist/store.js"
ORIGINAL_SHA = "fe52319fad22f35114facd1808253908dfcc69faf8343bc33e3ab7449aa2b824"
CANDIDATE_SHA = "3601654db4fb43b107b2989d384813cf5c84603fe29a4d6cf93836fb36e270d2"

def run(args, **kw):
    return sp.run(args, check=True, text=True, capture_output=True, **kw).stdout

def ct(*args):
    return ["pct", "exec", "251", "--", *args]

def source(ref):
    return run(["pct","exec","255","--","git","-C",REPO,"show",ref],timeout=30)

def integrity():
    actual=run(ct("sha256sum",ORIGINAL),timeout=15).split()[0]
    assert actual==ORIGINAL_SHA, ("Unexpected installed QMD hash",actual)
    print("ORIGINAL QMD SHA256",actual,flush=True)

def main():
    integrity()
    h=source(K13H)
    k=source(K11)
    old='QMD=LAB+"/app/node_modules/.bin/qmd"'
    assert k.count(old)==1
    k=k.replace(old,'QMD=os.environ["SKYNET_K13I_QMD"]',1)
    marker = '    prompts={"L04-DIAG":'
    assert k.count(marker) == 1
    policy = " Flujo de navegación QMD (adaptación de su skill oficial a MCP): identifica primero los requisitos de evidencia imprescindibles para responder al usuario. Para un identificador técnico conocido, usa una búsqueda lex por ese identificador, sin añadir nombres de otras entidades, en la colección pertinente; inspecciona hasta tres resultados y recupera con get el pasaje que define la entidad, no una referencia cruzada ni el índice. Para conceptos sin identificador exacto usa búsquedas tipadas con intent específico y lex/vec de un solo objetivo; no mezcles objetivos independientes en la misma llamada. Si varios objetivos ya están claros, emite búsquedas independientes en paralelo cuando sea posible. No consultes estado, recursos ni portadas salvo que resulte necesario. Comprueba las columnas completas en los pasajes; copia sus nombres literalmente en SQL y comprueba la respuesta final contra la evidencia. Prioriza cerrar los requisitos del usuario sobre investigaciones laterales; si una búsqueda exacta no da resultados, informa de que no encontraste coincidencias, no de que el término no existe. Cuando tengas evidencia suficiente, termina sin nuevas búsquedas redundantes; si queda algún requisito esencial sin evidencia, búscalo directamente antes de ampliar otros temas."
    k = k.replace(marker, "    common += " + repr(policy) + "\n" + marker, 1)
    # Only use questions covered by both K15-F indexes. E01 is original L01.
    arm="full"
    questions={"B01-ORACLE-SESSIONS":"¿Y cómo puedo saber qué sesiones tienen transacciones activas asociadas a esos segmentos? Dame una consulta de solo lectura y comprueba las vistas, columnas y condiciones de unión en los manuales.","B02-ORACLE-CDB":"¿Y si estoy en una CDB con varias PDB? ¿Qué cambiaría en la interpretación de la consulta anterior y cómo compruebo a qué contenedor pertenece cada transacción? No supongas que los identificadores de contenedor son DBID.","B03-PG-DELETE":"¿Y si en vez de actualizarla el otro proceso la borra? ¿Qué cambia en los dos niveles de aislamiento que acabamos de comentar?","B04-PG-BLOCKERS":"¿Y cómo puedo identificar desde otra sesión qué procesos están bloqueando a los que esperan? Dame una consulta SQL de solo lectura, verificando los nombres y los tipos de las funciones y columnas que utilices."}
    qstart=k.index('    prompts={"L04-DIAG":')
    qend=k.index('    put(ROOT/"prompts.json",prompts)',qstart)
    k=k[:qstart]+"    questions="+repr(questions)+"\n    prompts={key:q+common for key,q in questions.items()}\n"+k[qend:]
    old='PILOT=LAB+"/k09-four-manuals"'
    assert k.count(old)==1
    k=k.replace(old,'PILOT=LAB+"/k18-library-20261213-193035"',1)
    old='"QMD_CONFIG_DIR":PILOT+"/config/qmd",'
    assert k.count(old)==1
    k=k.replace(old,'"QMD_CONFIG_DIR":PILOT+"/config",\n    "INDEX_PATH":PILOT+"/index.sqlite",',1)
    # Both arms have a single pilot collection and product/version metadata.
    old_policy="en la colección pertinente"
    assert k.count(old_policy)==1
    k=k.replace(old_policy,"en la colección pertinente (oracle-11-2, oracle-12-2, oracle-19c, oracle-fmw-12-2-1-3-0, postgresql-14-25, postgresql-15-20, postgresql-16-16, postgresql-17-12, postgresql-18-7, solaris-11-3, solaris-unknown; no sustituyas versiones)",1)
    start=k.index("def pilot():")
    end=k.index("def main():",start)
    k=k[:start]+"def pilot():\n    receipt=json.loads(cat(251,PILOT+\"/results/k19-success.json\"))\n    assert receipt[\"status\"]==\"PASS\" and receipt[\"records\"]==118805 and receipt[\"cpu_restored\"] and receipt[\"output\"]==PILOT\n    cmd=ct(251,\"env\",*[k+\"=\"+v for k,v in MCP_ENV.items()],NODE,QMD,\"status\")\n    status=run(cmd,timeout=60).stdout\n    (ROOT/\"qmd-status.txt\").write_text(status)\n    normalized=status.replace(\",\",\"\")\n    if str(receipt[\"vectors\"])+\" embedded\" not in normalized or \"118805 files indexed\" not in normalized or \"Pending:\" in status:\n        raise RuntimeError(\"Unexpected K19 coverage: \"+status)\n    log(\"K21-B full library: \"+str(receipt[\"records\"])+\" docs, \"+str(receipt[\"vectors\"])+\" vectors\")\n    info=json.loads(run(ct(251,\"curl\",\"-fsS\",\"--max-time\",\"5\",\"http://192.168.0.171:6381/info\")).stdout)\n    assert info[\"model_dtype\"]==\"float32\" and info[\"model_id\"]==\"/opt/tei/models/bge-m3\",info\n    cfg=json.loads(run(ct(251,PY,\"-c\",\"import sys,json,yaml; print(json.dumps(yaml.safe_load(open(sys.argv[1]))))\",PILOT+\"/config/index.yml\")).stdout)\n    assert cfg[\"models\"][\"embed\"]==\"http://192.168.0.171:6381/v1#/opt/tei/models/bge-m3\"\n    assert cfg[\"models\"][\"embedOptions\"][\"revision\"]==\"tei-bge-m3-1.8.2\"\n    assert set(cfg[\"collections\"])=={\"oracle-11-2\",\"oracle-12-2\",\"oracle-19c\",\"oracle-fmw-12-2-1-3-0\",\"postgresql-14-25\",\"postgresql-15-20\",\"postgresql-16-16\",\"postgresql-17-12\",\"postgresql-18-7\",\"solaris-11-3\",\"solaris-unknown\"}\n    put(ROOT/\"full-library.json\",receipt)\n    return {\"command\":NODE,\"args\":[QMD,\"mcp\"],\"env\":MCP_ENV,\"timeout\":45,\"connect_timeout\":45}\n\n"+k[end:]
    # Resume the actual archived sessions (not a synthetic transcript).
    # First turns are K21-B exports; second turns resume this run's session.
    mapping={"B01-ORACLE-SESSIONS":"L04-DIAG","B02-ORACLE-CDB":"B01-ORACLE-SESSIONS",
             "B03-PG-DELETE":"E03-ISOLATION","B04-PG-BLOCKERS":"B03-PG-DELETE"}
    anchor='    t=time.monotonic()\n    try:\n        res["rc"]=watched(args,p,"answer.log",1240)'
    assert k.count(anchor)==1
    resume = """    source_case = RESUME_CASES[caseid]
    source_root = P('/root/skynet-research-batch/20261213T193808Z') if source_case in ('L04-DIAG','E03-ISOLATION') else ROOT
    previous=source_root/profile/source_case
    old=json.loads((previous/'result.json').read_text())
    assert old['status']=='COMPLETE' and old['route_ok'] and old['session_id'],old
    if source_root==ROOT:
        assert old.get('history_verified'), 'Previous follow-up history not verified'
    sid=old['session_id']
    prev=json.loads((previous/'session.jsonl').read_text())
    (p/'resume-before.json').write_text(json.dumps({'source_case':source_case,'session_id':sid,'messages':len(prev.get('messages',[]))}))
    args[-2:-2]=['--resume',sid]
    res['resume_from']=sid
    res['resume_case']=source_case
"""
    k=k.replace(anchor,resume+anchor,1)
    k=k.replace('def case(profile,mid,caseid,prompt,p,res):','RESUME_CASES='+repr(mapping)+'\ndef case(profile,mid,caseid,prompt,p,res):',1)
    anchor='        res["actual_calls"]=[c.get("function",{}).get("name") for c in calls]'
    assert k.count(anchor)==1
    audit="""        messages=s.get('messages',[])
        before_users=[m.get('content') for m in prev.get('messages',[]) if m.get('role')=='user']
        new_users=[i for i,m in enumerate(messages) if m.get('role')=='user' and m.get('content')==prompt]
        prior_users=[m.get('content') for m in messages[:new_users[-1]] if m.get('role')=='user'] if new_users else []
        res['history_verified']=bool(before_users and new_users and before_users[-1] in prior_users)
        res['new_turn_calls']=[c.get('function',{}).get('name') for m in messages[new_users[-1]+1:] for c in (m.get('tool_calls') or [])] if new_users else []
        res['prior_user_messages']=len(before_users)
        res['current_prompt_found']=bool(new_users)
        res['session_id_unchanged']=sid==old['session_id']
"""
    # sid is reassigned by the current usage receipt, so compare to old ID.
    k=k.replace(anchor,anchor+"\n"+audit,1)
    compile(k,"K21B-"+arm,"exec")
    before=run(ct("cat","/root/.hermes/profiles/research/config.yaml"),timeout=15)
    # Use a unique directory in the same npm scope for dependency resolution.
    dst=run(ct("mktemp","-d",PARENT+"/.qmd-k21b-XXXXXXXX"),timeout=15).strip()
    assert dst.startswith(PARENT+"/.qmd-k21b-") and "\n" not in dst
    try:
        # Reuse the exact validated patch, without executing K13-H's main().
        setup="import json,sys,shutil\nfrom pathlib import Path\n"
        setup+="ns={'__name__':'k13h_import'}\n"
        setup+="exec(compile("+repr(h)+",'K13H','exec'),ns)\n"
        setup+="dst=Path("+repr(dst)+")\n"
        setup+="assert ns['sha'](ns['ORIGINAL'])=="+repr(ORIGINAL_SHA)+"\n"
        setup+="shutil.copytree(ns['PKG'],dst,dirs_exist_ok=True,symlinks=True)\n"
        setup+="p=dst/'dist/store.js'\np.write_text(ns['patch'](p.read_text()))\n"
        setup+="assert ns['sha'](p)=="+repr(CANDIDATE_SHA)+",ns['sha'](p)\n"
        setup+="ns['run']([ns['NODE'],'--check',p])\n"
        setup+="print(json.dumps({'cli':str(dst/'dist/cli/qmd.js'),'sha256':ns['sha'](p)}))\n"
        candidate=json.loads(run(ct("env","PYTHONDONTWRITEBYTECODE=1",PY,"-"),input=setup,timeout=120))
        assert candidate["cli"]==dst+"/dist/cli/qmd.js"
        print("K21-B CANDIDATE",json.dumps(candidate),flush=True)
        print("K21-B ARM",arm,"same B15-D; four native resumed turns",flush=True)
        with tempfile.TemporaryDirectory(prefix="skynet-k21b-") as tmp:
            script=Path(tmp)/"k11-replay.py"
            script.write_text(k)
            env=dict(os.environ,SKYNET_K13I_QMD=candidate["cli"])
            child=sp.Popen([sys.executable,"-u",str(script)],env=env,start_new_session=True)
            def forward(sig,frame):
                if child.poll() is None:
                    child.send_signal(signal.SIGTERM)
            handlers={sig:signal.signal(sig,forward) for sig in (signal.SIGTERM,signal.SIGINT)}
            try:
                rc=child.wait()
            finally:
                for sig,handler in handlers.items():
                    signal.signal(sig,handler)
            after=run(ct("cat","/root/.hermes/profiles/research/config.yaml"),timeout=15)
            assert after==before,"Hermes research configuration NOT restored; inspect saved backup"
            print("K21-B profile restoration verified",flush=True)
            print("K21-B RUNNER RC (not acceptance verdict)",rc,flush=True)
            return rc
    finally:
        run(ct("rm","-rf","--",dst),timeout=60)
        integrity()
        print("K21-B temporary QMD removed; original verified",flush=True)

if __name__=="__main__":
    sys.exit(main())
