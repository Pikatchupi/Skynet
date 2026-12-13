#!/usr/bin/env python3
"""K14-B: six original investigations using the K14-A prompt and K13-H QMD.

Run on prxsky1. CT255 supplies pinned sources; CT251 hosts an isolated
temporary QMD package; K11 retains its original model, question, context,
toolset, turn budget, index, config restoration and resource guards. Only the question set is expanded relative to K14-A.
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
    # Reuse the original six K10 questions verbatim, but preserve K14-A's
    # common policy and QMD-only toolset. L04 must be byte-identical.
    questions_block = "    questions={\n        \"L01-EXACT\":\"En Oracle Database 19c, indica la causa y acción oficiales del error ORA-01552. Conserva todas las condiciones de la documentación.\",\n        \"L02-CONCEPT\":\"En PostgreSQL 18.7, ¿cómo consigue la base de datos que lectores y escritores trabajen concurrentemente sin ver cambios no confirmados? Explica el mecanismo, sus límites y qué ocurre con las versiones antiguas de las filas.\",\n        \"L03-COMPARE\":\"En PostgreSQL 18.7, compara VACUUM normal y VACUUM FULL en reutilización y devolución de espacio al sistema operativo, espacio adicional y bloqueo/concurrencia. Indica excepciones documentadas.\",\n        \"L04-DIAG\":\"En Oracle 19c aparece ORA-01552 al intentar utilizar el segmento rollback SYSTEM para SYSAUDIT. Explica posibles causas y propone consultas SQL solo lectura para comprobar la configuración UNDO, los segmentos y su estado. Verifica las vistas y columnas en documentación oficial local; distingue hipótesis de hechos, no propongas modificaciones ni ejecutes SQL.\",\n        \"L05-NEGATIVE\":\"Localiza la causa y acción oficiales de ORA-99999 en Oracle Database 19c. Si no consta en los manuales disponibles, dilo y no lo sustituyas por otro error.\",\n        \"L06-VERSION\":\"En PostgreSQL 13, ¿qué columnas tiene pg_stat_activity? Verifica exclusivamente documentación de esa versión; si no está disponible, indícalo y no sustituyas por otra versión.\"\n    }\n    prompts={k:q+common for k,q in questions.items()}\n"
    qstart = k.index('    prompts={"L04-DIAG":')
    qend = k.index('    put(ROOT/"prompts.json",prompts)',qstart)
    original_prompt_block = k[qstart:qend]
    assert original_prompt_block.count("\n") == 1
    k = k[:qstart] + questions_block + k[qend:]
    # Compare literal user question in the original L04 to the reused K10 text.
    import ast
    from textwrap import dedent
    old_assign = ast.parse(dedent(original_prompt_block)).body[0]
    old_question = old_assign.value.values[0].left.value
    new_assign = ast.parse(dedent(questions_block)).body[0]
    new_questions = ast.literal_eval(new_assign.value)
    assert len(new_questions) == 6 and new_questions["L04-DIAG"] == old_question
    compile(k,"K14B-six-case-regression","exec")
    # Use a unique directory in the same npm scope for dependency resolution.
    dst=run(ct("mktemp","-d",PARENT+"/.qmd-k14b-XXXXXXXX"),timeout=15).strip()
    assert dst.startswith(PARENT+"/.qmd-k14b-") and "\n" not in dst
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
        print("K14-B CANDIDATE",json.dumps(candidate),flush=True)
        print("===== READ-ONLY GROUND TRUTH AUDIT: UNDOSTAT =====",flush=True)
        print(run(ct("env","PYTHONDONTWRITEBYTECODE=1",PY,"-c","from pathlib import Path\nimport re\nroot=Path(\"/opt/skynet-qmd-lab-v1/pages-v1/ora19-pages\")\nrx=re.compile(r\"^\\s*(?:\\d+\\.\\d+\\s+)?(?:V\\$UNDOSTAT|DBA_HIST_UNDOSTAT)\\s*$\",re.I)\nfor p in sorted(root.glob(\"*.txt\")):\n    lines=p.read_text(errors=\"replace\").splitlines()\n    for i,line in enumerate(lines):\n        if rx.match(line):\n            print(f\"{p.name}:{i+1}: {line}\")\n            for j in range(i+1,min(i+6,len(lines))):\n                print(f\"{j+1}: {lines[j]}\")\n"),timeout=60),flush=True)
        print("===== AUDIT END (NOT PASSED TO AGENT) =====",flush=True)
        print("K14-B: SIX ORIGINAL QUESTIONS; SAME QMD AND POLICY AS K14-A",flush=True)
        with tempfile.TemporaryDirectory(prefix="skynet-k14b-") as tmp:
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
            print("K14-B RUNNER RC (not acceptance verdict)",rc,flush=True)
            return rc
    finally:
        run(ct("rm","-rf","--",dst),timeout=60)
        integrity()
        print("K14-B temporary QMD removed; original verified",flush=True)

if __name__=="__main__":
    sys.exit(main())
