#!/usr/bin/env python3
"""K21-D: full-library Hermes acceptance screen, K16-A-derived.
Run on prxsky1; one B15-D load, same K14-A guidance and K13-H isolated patch.
Four independent fresh questions; both source toolsets always available; no existing sessions modified.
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
    questions={"D01-LOCAL":"En Oracle 19c, ¿qué significa ORA-01078 y qué acción oficial recomienda Oracle?","D02-WEB":"¿Cuál es la versión estable más reciente de Proxmox VE publicada a fecha de hoy y cuándo se publicó? Resume las novedades principales de su anuncio oficial.","D03-MIXED":"En PostgreSQL 18.7, ¿qué diferencia hay entre Read Committed y Repeatable Read ante un UPDATE concurrente? ¿Es 18.7 la última versión de mantenimiento publicada actualmente de la rama 18?","D04-NO-TOOLS":"¿Cuánto es 17 por 23? Responde únicamente con el número."}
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
    k=k[:start]+"def pilot():\n    receipt=json.loads(cat(251,PILOT+\"/results/k19-success.json\"))\n    assert receipt[\"status\"]==\"PASS\" and receipt[\"records\"]==118805 and receipt[\"cpu_restored\"] and receipt[\"output\"]==PILOT\n    cmd=ct(251,\"env\",*[k+\"=\"+v for k,v in MCP_ENV.items()],NODE,QMD,\"status\")\n    status=run(cmd,timeout=60).stdout\n    (ROOT/\"qmd-status.txt\").write_text(status)\n    normalized=status.replace(\",\",\"\")\n    if str(receipt[\"vectors\"])+\" embedded\" not in normalized or \"118805 files indexed\" not in normalized or \"Pending:\" in status:\n        raise RuntimeError(\"Unexpected K19 coverage: \"+status)\n    log(\"K21-D full library: \"+str(receipt[\"records\"])+\" docs, \"+str(receipt[\"vectors\"])+\" vectors\")\n    info=json.loads(run(ct(251,\"curl\",\"-fsS\",\"--max-time\",\"5\",\"http://192.168.0.171:6381/info\")).stdout)\n    assert info[\"model_dtype\"]==\"float32\" and info[\"model_id\"]==\"/opt/tei/models/bge-m3\",info\n    cfg=json.loads(run(ct(251,PY,\"-c\",\"import sys,json,yaml; print(json.dumps(yaml.safe_load(open(sys.argv[1]))))\",PILOT+\"/config/index.yml\")).stdout)\n    assert cfg[\"models\"][\"embed\"]==\"http://192.168.0.171:6381/v1#/opt/tei/models/bge-m3\"\n    assert cfg[\"models\"][\"embedOptions\"][\"revision\"]==\"tei-bge-m3-1.8.2\"\n    assert set(cfg[\"collections\"])=={\"oracle-11-2\",\"oracle-12-2\",\"oracle-19c\",\"oracle-fmw-12-2-1-3-0\",\"postgresql-14-25\",\"postgresql-15-20\",\"postgresql-16-16\",\"postgresql-17-12\",\"postgresql-18-7\",\"solaris-11-3\",\"solaris-unknown\"}\n    put(ROOT/\"full-library.json\",receipt)\n    return {\"command\":NODE,\"args\":[QMD,\"mcp\"],\"env\":MCP_ENV,\"timeout\":45,\"connect_timeout\":45}\n\n"+k[end:]
    # Both toolsets always available, never force a source per case.
    # Generic policy preserves version/safety without naming expected routes.
    begin=k.index('    common=(')
    end=k.index('    questions=',begin)
    common=(" Responde en español, salvo que se solicite únicamente un número. "
            "Selecciona por ti mismo las fuentes necesarias; no uses herramientas si no aportan valor. "
            "Para documentación técnica de una versión concreta, prioriza manuales locales de esa versión cuando existan; "
            "para actualidad, comprueba fuentes públicas originales. Combina fuentes cuando sea necesario y distingue sus alcances. "
            "No transmitas contenido de documentación local, conversaciones, logs ni datos privados a Internet; "
            "solo términos públicos de búsqueda. No ejecutes comandos ni modifiques sistemas. "
            "Identifica fuentes, versiones y límites de la evidencia; no inventes citas. "
            "Si utilizas QMD, usa búsquedas tipadas por objetivo, rerank=false, sin expansión, "
            "y get con intervalos explícitos de hasta 100 líneas. "
            "Para identificadores técnicos, lex por identificador y colección pertinente; "
            "lee la definición real, no una referencia cruzada. "
            "Para conceptos usa lex/vec e intent acotado. "
            "Colecciones: oracle-11-2, oracle-12-2, oracle-19c, oracle-fmw-12-2-1-3-0, "
            "postgresql-14-25, postgresql-15-20, postgresql-16-16, postgresql-17-12, "
            "postgresql-18-7, solaris-11-3, solaris-unknown. No sustituyas versiones.")
    k=k[:begin]+"    common="+repr(common)+"\n"+k[end:]
    def change(a,b):
        nonlocal k
        assert k.count(a)==1,a
        k=k.replace(a,b,1)
    change('"-t","qmdpilot","--usage-file"','"-t","web,qmdpilot","--usage-file"')
    change('names=set_mcp_server_filter("qmdpilot")\nassert names==["qmdpilot"],names',
           'names=set_mcp_server_filter("web,qmdpilot")\nassert names==["web","qmdpilot"],names')
    change('set(names)=={\n                         "mcp__qmdpilot__query"',
           'set(names)=={\n                         "web_search","web_extract","mcp__qmdpilot__query"')
    # Test the already selected local Forage route explicitly, not the unknown
    # native provider from K21-C. No changes to credentials or global profile.
    change("d['mcp_servers']={'qmdpilot':json.loads(sys.argv[1])}",
           "d['mcp_servers']={'qmdpilot':json.loads(sys.argv[1])}\n"
           "w=d.setdefault('web',{})\n"
           "w.update(backend='firecrawl',search_backend='firecrawl',extract_backend='firecrawl',"
           "keyless_fallback=False,keyless_rescue=False,cache_enabled=False)")
    # A provider smoke alone does not establish gateway route; preserve actual
    # HTTP journal for the same per-case time windows. Do not expose credentials.
    change('    t=time.monotonic()\n    try:\n        res["rc"]=watched(args,p,"answer.log",1240)',
           '    cfg_before=cat(251,"/root/.hermes/profiles/research/config.yaml")\n'
           '    import hashlib\n'
           '    (p/"config-fingerprint.txt").write_text(hashlib.sha256(cfg_before.encode()).hexdigest())\n'
           '    web_since=run(ct(259,"date","+%Y-%m-%d %H:%M:%S")).stdout.strip()\n'
           '    t=time.monotonic()\n    try:\n        res["rc"]=watched(args,p,"answer.log",1240)')
    change('        res["wall_s"]=round(time.monotonic()-t,3)\n        put(p/"result.json",res)',
           '        res["wall_s"]=round(time.monotonic()-t,3)\n'
           '        j=run(ct(259,"journalctl","-u","forage.service","--since",web_since,"--no-pager","-o","short-iso"),timeout=30,check=False)\n'
           '        (p/"forage-journal.log").write_text(j.stdout+j.stderr)\n'
           '        res["forage_http_lines"]=[line for line in j.stdout.splitlines() if ("POST /v2/search" in line or "POST /v2/scrape" in line) and "200" in line]\n'
           '        put(p/"result.json",res)')
    change('            res["qmd_used"]=any(n.endswith("_query") and n.startswith("mcp__qmdpilot__") for n in res["actual_calls"] if isinstance(n,str))',
           '''            q=any(n=="mcp__qmdpilot__query" for n in res["actual_calls"])
            g=any(n in ("mcp__qmdpilot__get","mcp__qmdpilot__multi_get") for n in res["actual_calls"])
            w=any(n in ("web_search","web_extract") for n in res["actual_calls"])
            res["observed_route"]="mixed" if q and w else "local" if q else "web" if w else "none"
            res["expected_route"]={"D01-LOCAL":"local","D02-WEB":"web","D03-MIXED":"mixed","D04-NO-TOOLS":"none"}[caseid]
            res["route_choice_match"]=res["observed_route"]==res["expected_route"]
            res["local_read"]=g
            res["web_extract_used"]="web_extract" in res["actual_calls"]
            res["web_search_used"]="web_search" in res["actual_calls"]
            res["missing_tool_errors"]=sum("does not exist in this session" in str(m.get("content")) for m in s.get("messages",[]) if m.get("role")=="tool")
            res["forage_http_observed"]=bool(res.get("forage_http_lines"))
            res["screen_candidate"]=bool(res["route_choice_match"] and not res["missing_tool_errors"] and (not q or g) and (not w or res["forage_http_observed"]))
            if caseid=="D04-NO-TOOLS":
                res["screen_candidate"]=res["screen_candidate"] and not res["actual_calls"]
            # Manual review still needed: content, actual tool responses, source quality,
            # journal correlation, backend and no leakage of local evidence.
'''.rstrip())
    # Preflight explicit service before model, read-only (no package install).
    change('    log("ROOT="+str(ROOT))\n    server_cfg=pilot()',
           '    log("ROOT="+str(ROOT))\n'
           '    health=run(ct(251,"curl","-fsS","--max-time","10","http://192.168.0.173:3672/health"),timeout=15)\n'
           '    (ROOT/"forage-health.json").write_text(health.stdout)\n'
           '    assert run(ct(259,"systemctl","is-active","forage.service")).stdout.strip()=="active"\n'
           '    server_cfg=pilot()')
    # Separate discovery in a CLI subprocess is not readiness in the running gateway.
    # Require its own reconciliation event after the profile was changed, before loading GPU.
    anchor='    run(ct(251,PY,"-c",setup,json.dumps(server_cfg)))'
    assert k.count(anchor)==1
    k=k.replace(anchor, '    mcp_since=run(ct(251,"date","+%Y-%m-%d %H:%M:%S")).stdout.strip()\n'+anchor,1)
    anchor='    idle()\n    profile="B15-D"'
    assert k.count(anchor)==1
    guard="""    log("Waiting for live research gateway MCP reconciliation since "+mcp_since)
    deadline=time.monotonic()+150
    while True:
        live=run(ct(251,"tail","-n","250","/root/.hermes/profiles/research/logs/gateway.log"),check=False).stdout
        events=[line for line in live.splitlines() if line[:19]>=mcp_since and
                "MCP servers reconciled with config (research)" in line]
        (ROOT/"gateway-reconcile.log").write_text("\\n".join(events)+"\\n")
        if events and "added=['qmdpilot']" in events[-1]:
            log("LIVE GATEWAY READY "+events[-1])
            break
        if time.monotonic()>=deadline:
            raise RuntimeError("Live gateway did not confirm QMD reconciliation; no model loaded")
        time.sleep(3)
"""
    k=k.replace(anchor,guard+anchor,1)
    compile(k,"K21D-"+arm,"exec")
    before=run(ct("cat","/root/.hermes/profiles/research/config.yaml"),timeout=15)
    # Use a unique directory in the same npm scope for dependency resolution.
    dst=run(ct("mktemp","-d",PARENT+"/.qmd-k21d-XXXXXXXX"),timeout=15).strip()
    assert dst.startswith(PARENT+"/.qmd-k21d-") and "\n" not in dst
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
        print("K21-D CANDIDATE",json.dumps(candidate),flush=True)
        print("K21-D ARM",arm,"same B15-D; native mixed tool selection",flush=True)
        with tempfile.TemporaryDirectory(prefix="skynet-k21d-") as tmp:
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
            print("K21-D profile restoration verified",flush=True)
            print("K21-D RUNNER RC (not acceptance verdict)",rc,flush=True)
            return rc
    finally:
        run(ct("rm","-rf","--",dst),timeout=60)
        integrity()
        print("K21-D temporary QMD removed; original verified",flush=True)

if __name__=="__main__":
    sys.exit(main())
