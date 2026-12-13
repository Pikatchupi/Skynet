#!/usr/bin/env python3
"""K16-A: paired Hermes pilot using K15-F indexes, K14-A policy and K13-H QMD.

Run on prxsky1. CT255 supplies pinned sources; CT251 hosts an isolated
temporary QMD package; K11 retains its model, context, toolset, turn budget,
config restoration and resource guards. Run once per arm; identical four questions and model settings; index and questions differ from K14-B. No full-corpus claim.
No permanent change to the installed QMD package or corpus.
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
    arm=sys.argv[1]
    assert arm in ("flat","structured")
    questions={"E01-EXACT":"En Oracle Database 19c, indica la causa y acción oficiales del error ORA-01552. Conserva todas las condiciones de la documentación.","E02-CROSS-PAGE":"En Oracle Database 19c, explica qué información ofrecen V$ROLLSTAT y V$UNDOSTAT y en qué se diferencian. Enumera las columnas de cada vista, verifica sus nombres y proporciona una consulta SQL de solo lectura por vista para comprobar el estado de los segmentos y el consumo de undo. No ejecutes SQL ni propongas modificaciones.","E03-ISOLATION":"En PostgreSQL 18.7, explica cómo cambia la visibilidad de los datos entre dos SELECT sucesivos de una misma transacción en Read Committed y Repeatable Read. Explica también la excepción de las propias modificaciones de la transacción y qué ocurre si un UPDATE encuentra una fila modificada concurrentemente en Read Committed.","E04-HOLDOUT":"En Oracle Database 19c, identifica la causa y acción oficiales de ORA-01078. Cita la documentación local."}
    qstart=k.index('    prompts={"L04-DIAG":')
    qend=k.index('    put(ROOT/"prompts.json",prompts)',qstart)
    k=k[:qstart]+"    questions="+repr(questions)+"\n    prompts={key:q+common for key,q in questions.items()}\n"+k[qend:]
    old='PILOT=LAB+"/k09-four-manuals"'
    assert k.count(old)==1
    k=k.replace(old,'ARM='+repr(arm)+'\nPILOT=LAB+"/k15f-20261213-165154/"+ARM',1)
    old='"QMD_CONFIG_DIR":PILOT+"/config/qmd",'
    assert k.count(old)==1
    k=k.replace(old,'"QMD_CONFIG_DIR":PILOT+"/config",\n    "INDEX_PATH":PILOT+"/index.sqlite",',1)
    # Both arms have a single pilot collection and product/version metadata.
    old_policy="en la colección pertinente"
    assert k.count(old_policy)==1
    k=k.replace(old_policy,"en la colección pertinente (en este piloto se llama pilot)",1)
    start=k.index("def pilot():")
    end=k.index("def main():",start)
    k=k[:start]+"def pilot():\n    cmd=ct(251,\"env\",*[k+\"=\"+v for k,v in MCP_ENV.items()],NODE,QMD,\"status\")\n    status=run(cmd,timeout=30).stdout\n    (ROOT/\"qmd-status.txt\").write_text(status)\n    expected_docs,expected_vectors= (5,21) if ARM==\"flat\" else (77,79)\n    if f\"{expected_vectors} embedded\" not in status.replace(\",\",\"\") or f\"{expected_docs} files indexed\" not in status or \"Pending:\" in status:\n        raise RuntimeError(\"Unexpected K15-F coverage: \"+status)\n    log(\"K16-A \"+ARM+\": \"+str(expected_docs)+\" docs, \"+str(expected_vectors)+\" vectors\")\n    info=json.loads(run(ct(251,\"curl\",\"-fsS\",\"--max-time\",\"5\",\"http://192.168.0.171:6381/info\")).stdout)\n    assert info[\"model_dtype\"]==\"float32\" and info[\"model_id\"]==\"/opt/tei/models/bge-m3\",info\n    cfg=json.loads(run(ct(251,PY,\"-c\",\"import sys,json,yaml; print(json.dumps(yaml.safe_load(open(sys.argv[1]))))\",PILOT+\"/config/index.yml\")).stdout)\n    assert cfg[\"models\"][\"embed\"]==\"http://192.168.0.171:6381/v1#/opt/tei/models/bge-m3\"\n    assert cfg[\"models\"][\"embedOptions\"][\"revision\"]==\"tei-bge-m3-1.8.2\"\n    assert set(cfg[\"collections\"])=={\"pilot\"}\n    put(ROOT/\"comparison-arm.json\",{\"arm\":ARM,\"index\":PILOT,\"documents\":expected_docs,\"vectors\":expected_vectors})\n    return {\"command\":NODE,\"args\":[QMD,\"mcp\"],\"env\":MCP_ENV,\"timeout\":45,\"connect_timeout\":45}\n\n"+k[end:]
    compile(k,"K16A-"+arm,"exec")
    # Use a unique directory in the same npm scope for dependency resolution.
    dst=run(ct("mktemp","-d",PARENT+"/.qmd-k16a-XXXXXXXX"),timeout=15).strip()
    assert dst.startswith(PARENT+"/.qmd-k16a-") and "\n" not in dst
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
        print("K16-A CANDIDATE",json.dumps(candidate),flush=True)
        print("K16-A ARM",arm,"same B15-D and four paired questions",flush=True)
        with tempfile.TemporaryDirectory(prefix="skynet-k16a-") as tmp:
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
            print("K16-A RUNNER RC (not acceptance verdict)",rc,flush=True)
            return rc
    finally:
        run(ct("rm","-rf","--",dst),timeout=60)
        integrity()
        print("K16-A temporary QMD removed; original verified",flush=True)

if __name__=="__main__":
    sys.exit(main())
