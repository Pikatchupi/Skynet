# SKYNET — Ejecución reproducible de ingestión (operador y agentes)
Fecha: 2026-12-23. Complemento operativo obligatorio de [INGESTION-MASTER](INGESTION-MASTER.md), que es la única puerta de entrada. Este anexo permite preparar y ejecutar una campaña futura sin reconstruir la historia por chat. Las recetas nativas y los gates de KNOWLEDGE09 están validados; los bloques parametrizados nuevos aquí son recetas documentales derivadas de ellos, NO un ejecutor end-to-end probado ni permisos concedidos. Si un gate no se cumple, detener esa etapa, registrar evidencia y escalar. No arreglar a ciegas ni confundir una prueba de sintaxis con una ejecución real.

## A. Orden recibida, alcance y autorización

Ejemplo de orden futura: «Lee INGESTION-MASTER.md completo y este anexo en Pikatchupi/Skynet main, comprueba el HEAD y el estado real. Incorpora el PDF X a Knowledge siguiendo el procedimiento oficial. Usa los artefactos ya existentes, no alteres otros documentos ni SKYDEV. Detente ante revisión humana, permisos insuficientes o riesgos no autorizados y entrega evidencia». La orden no concede privilegios nuevos. En SKYNET, la política [ACCESS-POLICY](../../infrastructure/ACCESS-POLICY.md) exige aprobación de escrituras/archivo, mantenimiento de servicio/GPU, admisión semántica y promoción según alcance. No solicitar otra vez una autorización explícita que ya cubra esa acción y ventana; para excepciones/destrucción o cambio de alcance solicitar aprobación específica. Nunca borrar originales, alterar otras colecciones, ejecutar sudo ilimitado, publicar por WAN o enviar PDFs privados a un tercero.

El agente de CT274 trabaja como hermes, identidad SSH henry; comprobar alias y host key existentes, no usar root SSH. Lectura constatada en CT270, cuatro originales NAS e infraestructura; privilegio de escritura/operación en producción aún pendiente de delegación. QMD MCP es consulta, no administración. Proxmox REST/host diagnostics no son un bypass para escribir. Si se requiere root u otro usuario de servicio, proporcionar al operador el bloque correspondiente con sus parámetros y esperar evidencia o usar un mecanismo acotado posteriormente aprobado. El trabajo no se considera autónomo hasta validar esos mecanismos.

## B. Preparación y reanudación (una vez por campaña)

1. En CT274 como hermes, usar el checkout autorizado ~/skynet-repo. Comprobar git status --short, git remote -v (no imprimir credenciales), git fetch origin main, git rev-parse origin/main y HEAD. Si limpio y se autoriza actualizar, git pull --ff-only origin main; si divergencia/cambios locales, parar antes de sobrescribir. Leer AGENTS, PROJECTS, CURRENT_STATE, ROADMAP, ACCESS-POLICY, INGESTION-MASTER y este anexo completos para la tarea, y scripts referidos en la etapa que se ejecuta. [ACCEPTANCE-20261223](ACCEPTANCE-20261223.md) es evidencia, no valores universales. Si hay una edición posterior de runbook o herramienta, prevalece la evidencia/decisión vigente; registrar el commit usado. No usar checkout de SKYDEV ni los comandos con hosts históricos de Research.
2. En prxsky1, operador verifica CT270=skynet-knowledge, CT272=skynet-inference; no reasignar GPU ni detener CTs. En CT270, verificar hostname, mount /srv/skynet/library y Biblioteca/Entrada, espacio local suficiente para candidato/SQLite backup y artefactos, catálogo, actividad reciente y jobs de la campaña. En host comprobar GPU, lock /run/lock/skynet-knowledge-gpu.lock y health de Basalt. No parar nada en preflight. El lock de GPU es exclusivo F1/embeddings; F2 depende de Basalt cargado. No competir con escritor QMD o campaña de otro operador. Serializar campañas y promoción (una campaña escritora a la vez; el lock GPU no serializa intake/index/promotion). Para operación automatizada aún falta lock global y autoridad de servicio; coordinar manualmente mientras tanto.
3. Identificar fuentes solicitadas por SHA256 completo y nombre canónico (no por título aproximado). Contrastar catálogo ROOT/intake/catalog.json y originales NAS/staging; ROOT=/var/lib/skynet/knowledge, BASE=/opt/skynet/knowledge, PY=/opt/skynet/mineru/bin/python. Para cada SHA, revisar recibo conversion, auditoría enlazada al ZIP, attempts F2 con assessment, decisión de admisión por SHA/artefacto y manifiesto de corpus servido. Leer solo resultados de los documentos solicitados/controles; no volcar 94 MB de manifest al contexto.
4. Capturar configuración productiva efectiva sin secretos: en CT270, systemctl show skynet-qmd-mcp.service -p MainPID -p ActiveState -p EnvironmentFiles -p ExecStart; grep de INDEX_PATH, QMD_CONFIG_DIR, XDG_CONFIG_HOME, QMD_FORCE_CPU, QMD_EMBED_PARALLELISM desde /etc/skynet/knowledge/qmd.env. Confirmar mismas rutas del entorno del MainPID cuando el listener esté listo. El directorio productivo actual conocido es ROOT/qmd/pilot-approved-20261223-092158, pero obtenerlo vivo; no usar ROOT/qmd/index.sqlite como producción por defecto (ahora es versión anterior). Registrar generación/base de partida y volver a verificarla antes de promoción para no revertir otra actualización.
5. Contrastar scripts instalados por SHA256 con el blob del repo (git show HEAD:ruta > archivo temporal, sha256sum local y remoto). Verificar versión MinerU/DocVortex/ONNX/Pillow, config SHA, QMD 2.9.0, Node24.24.0, parche K22-A y modelos ya fijados en [README](README.md) / [master](INGESTION-MASTER.md). No reinstalar ni actualizar si coinciden. Diferencia de revisión/config/modelo: parar y decidir migración por separado; no invalidar silenciosamente recibos válidos. Para trabajo largo usar systemd-run de nombre único, logs y recibos, no confiar en una sesión SSH viva. No lanzar de nuevo unidad activa. Si se desconoce resultado, reconciliar artefactos e identidad antes de reintentar.

Registro de campaña persistente local (no necesariamente enviado a Git; evitar contenido privado): identificador único UTC, modo (solo revisión/ingesta), commit, alcance y autorización, base productiva, por cada fuente SHA, producto, versión, edición, nombre canónico, original/staging, estado por etapa, tiempos, ruta y hash de cada evidencia, job IDs, decisión humana, next_action. Usar estados independientes, no inferirlos del catálogo. Ejemplo de decisión de admisión JSON por fuente (campos obligatorios, valores reales; no copiar placeholders):

~~~json
{
  "source_sha256": "<64 hex>",
  "source": "<nombre canónico>",
  "product": "<producto>",
  "version": "<versión o unknown>",
  "edition": "<edición o unknown>",
  "zip_sha256": "<hash>",
  "audit": "<audit-dir>",
  "attempt": "<attempt-dir>",
  "stage": "enhanced",
  "md_sha256": "<hash>",
  "json_sha256": "<hash>",
  "decision": "admitted",
  "reason": "<evidencia y defectos residuales>",
  "approval": "<operador/decisión/fecha>",
  "evidence": ["<rutas de informes>"]
}
~~~

Para HTML, sustituir hashes de artefacto por hash manifest de HTML + hashes de páginas, edición, URL/anclas y evidencia de equivalencia; mantener SHA del catálogo como identidad, no confundirlo con hash de HTML. Para REVIEW/cuarentena, no admitir, conservar todos los artefactos y motivo. Separar registro explícito de admisión de assessment.json y selection.json técnicos; no alterarlos para hacerlos decir que un REVIEW fue OK.

### Parámetros del operador (resolver una vez, nunca copiar los valores históricos)

| Variable | Resolución |
|---|---|
| ROOT, BASE, PY | ROOT=/var/lib/skynet/knowledge, BASE=/opt/skynet/knowledge, PY=/opt/skynet/mineru/bin/python (en CT270). |
| STAMP | date -u +%Y%m%d-%H%M%S; uno por campaña; comprobar unicidad y sufijar si colisión. |
| PLAN | TSV nuevo y revisado, en espacio de trabajo local autorizado, no en Entrada. |
| NAME, AUDIT, ATTEMPTS | basename canónico según catálogo SHA, audit-dir asociado a ese ZIP, array Bash de paths absolutos attempt por SHA aprobados. |
| F1_WRAPPER | Ruta host real de gpu-batch.sh revisado y cotejado con Git; si no está instalado, operador debe desplegar copia verificada en ubicación aprobada antes de ejecución. |
| REPO, MIRROR | Checkout actualizado verificado, espejo local accesible, MIRROR apunta a html-corpus/mirror-20261216 para los dos libros históricos. No transferir nada privado a Git. |
| OLD, DELTA, OUT | OLD=directorio padre de INDEX_PATH efectivo y QMD_CONFIG_DIR congruente; DELTA=ROOT/qmd/pilot-delta-STAMP; OUT=ROOT/qmd/pilot-approved-STAMP, ambos nuevos. Fijarlos y guardar el plan; no regenerar en cada etapa. |
| PREVDB, MODEL, FINGERPRINT, VECEXT | Snapshot base consistente, valores nativos del índice verificados contra pin, extensión sqlite-vec efectiva de la instalación; ver F1. |
| CONTROL_* | Colección/identificador/URI/frase/fuente verificadas de un documento nuevo, elegidas en G; fijar todas antes de H. |

Ejecutar los bloques en el entorno indicado, en sesión Bash con set -Eeuo pipefail y variables resueltas; los placeholders no son instrucciones literales. Guardar comandos/plan y recibos en el directorio autorizado de campaña. Si falta un parámetro o permiso, informar qué falta y cómo comprobarlo; no inventarlo ni pasar al siguiente estado.

### Tabla de recuperación (primera etapa pendiente)

| Evidencia observable | Actuación |
|---|---|
| SHA ya presente en corpus activo y decisión vigente | No operación; comprobar evidencia y recuperar si se solicita; no parar GPU. |
| Original en Entrada sin catálogo | Intake scan/plan/apply previa autorización. |
| Catalogado, sin recibo válido | F1, salvo REVIEW previo o discrepancia no diagnosticada. |
| Recibo válido sin auditoría del ZIP exacto | Auditoría únicamente. |
| Auditoría válida sin intento F2 completo | F2 solo de pendientes; si se necesita esperar la GPU Basalt, esperar. |
| F2 completo sin decisión o REVIEW | Revisar, no reejecutar automáticamente. |
| Admisión válida no presente en producción | Preparar/actualizar candidato incremental. |
| Candidato lexical válido, contenidos pendientes | Embedding incremental; no regenerar los completos. |
| Candidato con embeddings completos | Aceptación/operador/promoción, no repetir F1/F2/embed. |
| Job activo o una etapa interrumpida | Monitorizar el job propio; reconciliar evidencia, restaurar inferencia si procede. Reanudar desde el último gate íntegro. |
| Cambio de SHA de fuente o versión | Nueva identidad, decisión explícita de coexistencia/sustitución; no sobreescribir ni dar de baja edición antigua por coincidencia de nombre. |

## C. Entrada → conversión → auditoría → posproceso

Ejecutar en CT270 como identidad autorizada, salvo F1 wrapper host. Variables de ejemplo: ROOT, BASE, PY de B; NAME exactamente basename del destination de catálogo. Los comandos no son un único bloque ciego: inspeccionar resultado y pasar al siguiente estado solo si el gate corresponde a ese SHA.

~~~bash
cd /opt/skynet/knowledge
PY=/opt/skynet/mineru/bin/python
"$PY" intake.py scan
# Preparar TSV autorizado fuera de Entrada, con source relativo a Entrada,
# sha256, destination relativo a Biblioteca, evidence.
"$PY" intake.py plan "$PLAN"
# Tras aprobación de archivo:
"$PY" intake.py apply "$PLAN"
~~~

Consultar portada/part number, edición/fecha/producto; conservar unknown antes que adivinar. El catálogo registra SHA y destino; plan valida conflicto, archivo duplicado, nombre canónico; apply comprueba staging/NAS, hardlink y catálogo antes de retirar Entrada. Si SHA ya catalogado idéntico, no crear otra conversión. El plan puede tomar lock, no es inspección estrictamente read-only. No usar exclude como cuarentena (elimina nombres originales, solo con autorización destructiva).

F1: con NAME ya fijado, el operador en prxsky1 ejecuta:

~~~bash
pct exec 270 -- /opt/skynet/mineru/bin/python /opt/skynet/knowledge/convert.py --plan "$NAME"
# Solo si pendientes y ventana autorizada; F1_WRAPPER es la COPIA verificada
# de gpu-batch.sh en host, no una ruta adivinada.
systemd-run --unit="skynet-f1-$STAMP" /bin/bash "$F1_WRAPPER" "$NAME"
journalctl -u "skynet-f1-$STAMP" -n 40 --no-pager
~~~

Verificar --plan muestra número esperado, lock, GPU Basalt, Vulkan discreta. Native convert.py ejecuta mineru-kit parse PDF --tier advanced --ocr-mode txt --pages all --format zip, MINERU_CONFIG=/etc/skynet/knowledge/mineru-config.yaml, MINERU_MODEL_ONNX_DEVICE=gpu, VK_DRIVER_FILES=/usr/share/vulkan/icd.d/nvidia_icd.json. Timeout max(600,páginas*6), ZIP CRC, middle_json full_document/page count/reload native, structured_content, WebGPU layout, recibo atómico. No iniciar con PENDING_DOCS=0. Wrapper existente tiene contingencia de stop CT270 si VRAM persiste; **no usar autónomamente esa contingencia ni autorizarla implícitamente**: detener y restaurar bajo control operador; futuro wrapper general deberá eliminarla o requerir autorización separada. Revisar health y /v1/models loaded qwen4-base después de cualquier resultado. Si ventana nightly autorizada: --nightly --deadline ISO8601 con offset real, ver §2 master, sin lanzar otros trabajos; nunca aplicar a todo catálogo por una orden de un solo documento.

Auditoría CPU: con recibo completo y staging íntegro, en CT270:

~~~bash
"$PY" -u "$BASE/audit.py" "$NAME"
~~~

El script crea campaign-* con symlinks a staging/ZIP/log y latest-audit apuntando a audit-*. Guardar ruta que corresponde a NAME/SHA/ZIP, no seleccionar «último audit» global. Comprobar 01-campaign.json, 02-summary.json, 03-pages.json, 04-identifiers.json, 05-table-candidates.json, 06-page-evidence.json, 07-warnings.json, 08-audit-errors.json y 09-summary.tsv. Evidencia: zip_ok, middle_coverage_ok, structured_coverage_ok, full_document y errors vacío, resumen por cada nombre. Heurísticos comparan pdftotext -layout, identificadores y tablas; usar páginas originales para anomalías (índice0 +1 para pdftotext -f/-l), sample defectos reales y secciones técnicas; no umbral arbitrario. Si error material, cuarentena/revisión; si solo señal, documentar contraste. No reejecutar auditoría existente aunque existan WARN.

F2: AUDIT absoluto ya comprobado, con solo fuentes pendientes. Basalt activo y health/model; sin F1 o embedding GPU simultáneo. En CT270:

~~~bash
curl -fsS --max-time 10 http://skynet-inference.pika.com.es:8134/v1/models
export SKYNET_LLM_BASE_URL=http://skynet-inference.pika.com.es:8134/v1
export SKYNET_LLM_MODEL=qwen4-base
# Usar autenticación local aprobada: "local" es el valor convencional sin API key
# de esta instalación, no una credencial a reutilizar en otros proveedores.
: "${SKYNET_LLM_API_KEY:?Configurar mecanismo local aprobado}"
"$PY" -u "$BASE/postprocess.py" "$AUDIT"
~~~

Para lote largo, operador lanza esa misma ejecución (con entorno explícito) en systemd-run CT270 y guarda unidad/log; no pasar secretos por argumentos ni journal. postprocess.py NO omite attempts ya válidos: si auditoría mixta contiene completos, construir previamente campaña de pendientes con los mismos ZIP/recibos (audit.py para esos pendientes solo si no existe auditoría apta; si ya auditados, conservar referencias, no reauditar automáticamente; usar receta C1 para un SHA pendiente sin assessment). postprocess_doc.py usa LLMAidedConfig, cross_page_table_cell_merge primero, title_leveling después en el mismo objeto; temperature nativa .1/.7, thinking false, concurrency1, render y skip_defaults=True. No modificar prompts ni títulos nativos. Verificar attempt exacto: baseline.md, merged.md/json, enhanced.md/json, report.json, assessment.json, postprocess.log; hashes zip/staging, pages, flags source_unchanged/baseline_matches_zip_md/cells_reload_ok/roundtrip_ok/only_heading_levels_changed, status/contadores y hashes de assessment. RC1 puede indicar REVIEW de una fuente; no declarar todo fallido ni rerun masivo. Sin assessment válido = incompleto. Mantener todos los attempts.

### C1. Reanudación F2 cuando el audit existente contiene varias fuentes

No volver a auditar por conveniencia ni copiar un informe recortado y presentarlo como campaña original. postprocess.py carece de filtro. El operador puede reproducir la invocación por documento del driver, con la misma validación y timeout; seleccionar NAME/SHA y AUDIT ya validados, detener si hay cualquier intento íntegro previo o una revisión no resuelta. Esta receta manual deriva del código real; todavía no está validada como executor autónomo. No inventar receipt/assessment. En CT270, con entorno F2 explícito de C y autorización, usar:

~~~bash
"$PY" - "$AUDIT" "$NAME" <<'PY'
import hashlib,json,os,subprocess,sys,tempfile
from pathlib import Path
root=Path("/var/lib/skynet/knowledge")
audit=Path(sys.argv[1]).resolve(); name=sys.argv[2]
assert audit.is_relative_to(root/"audits")
for k in ("SKYNET_LLM_BASE_URL","SKYNET_LLM_MODEL","SKYNET_LLM_API_KEY"):
    assert os.environ.get(k),k
assert os.environ["SKYNET_LLM_BASE_URL"]=="http://skynet-inference.pika.com.es:8134/v1"
assert os.environ["SKYNET_LLM_MODEL"]=="qwen4-base"
def load(p): return json.loads(p.read_text())
def sha(p):
    with p.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()
assert not load(audit/"08-audit-errors.json")
summaries=load(audit/"02-summary.json")
assert len(summaries)==len(load(audit/"01-campaign.json"))
[s]=[s for s in summaries if s["document"]+".pdf"==name]
assert all(s[k] for k in ("zip_ok","middle_coverage_ok","structured_coverage_ok","full_document"))
[(h,e)]=[(h,e) for h,e in load(root/"intake/catalog.json").items() if Path(e["destination"]).name==name]
assert e.get("status")!="excluded_by_operator"
parent=root/"conversions"/h
r=load(parent/"receipt.json"); archive=parent/r["artifact"]
assert r["source_sha256"]==h and r["destination"]==e["destination"] and sha(Path(e["staging"]))==h
assert sha(archive)==r["zip_sha256"] and r["pages"]==s["pages"]
assert (audit.parent/"outputs"/(s["document"]+".zip")).resolve()==archive.resolve()
dest=root/"postprocess"/h
dest.mkdir(parents=True,exist_ok=True)
# Any existing assessment requires an explicit reconciliation decision first.
assert not list(dest.glob("attempt-*/assessment.json")), "Existing assessment: stop and reconcile"
attempt=Path(tempfile.mkdtemp(prefix="attempt-",dir=dest))
print("START",name,attempt,flush=True)
with (attempt/"postprocess.log").open("w") as log:
    subprocess.run([sys.executable,"-u","/opt/skynet/knowledge/postprocess_doc.py",str(archive),str(attempt)],stdout=log,stderr=subprocess.STDOUT,check=True,timeout=max(900,r["pages"]*15))
report=load(attempt/"report.json")
ok=(report["status"]=="OK" and report["only_heading_levels_changed"] and report["baseline_matches_zip_md"] and report["pages"]==r["pages"] and report["source"]["zip_sha256"]==r["zip_sha256"] and sha(archive)==r["zip_sha256"])
result={"source_sha256":h,"zip_sha256":r["zip_sha256"],"audit":str(audit),"status":"postprocessed_pending_review" if ok else "review","enhanced_md_sha256":sha(attempt/"enhanced.md"),"enhanced_json_sha256":sha(attempt/"enhanced.json")}
(attempt/"assessment.json").write_text(json.dumps(result,indent=2)+"\n")
print(result["status"],attempt)
if not ok: raise SystemExit("REVIEW: no admisión automática")
PY
~~~

No borrar attempts incompletos. Si existe assessment inconsistente o intento REVIEW, no saltar guard; decidir con operador sobre evidencia. Este bloque es solo para SHA pendiente de F2 sin assessment, bajo ejecución supervisada.

## D. Decisión semántica y HTML oficial

Aplicar tabla del master §5; inspeccionar diferencias a nivel de filas/celdas, texto/código/identificadores, páginas, comparando original por pdftotext -layout y render si es necesario. F2 OK: enhanced, título-only REVIEW: merged, merge fallido: no síntesis de filas ni aprobación por número de respuestas LLM; comprobar pares de páginas/filas y decisión humana por SHA. Si falla materialmente: conservar PDF + ZIP + informe + attempts, no indexar. Priorizar HTML oficial de exactamente la misma edición; si no existe, test acotado con conversor mantenido y autorizado o reparación individual con evidencia, no inventar texto. Una cuarentena no impide continuar con fuentes sanas. Decisiones históricas 4 merge reviews y 15 title-only están en FIDELITY-REVIEW, aprobadas y cerradas, no repetirlas.

HTML R05: recuperar espejo Git existente, desde html-corpus:
~~~bash
cd "$REPO/html-corpus/mirror-20261216"
sha256sum -c ../SHA256SUMS-mirror-20261216.txt
~~~
95/95 en campaña inicial. SOA E96877-03 y Data Guard E41134-03 ya están en producción; sus 1022 registros se conservan al copiar corpus, NO ejecutar prepare-html-r05.py sobre corpus actual (es fijado a 121468 PDF, selección 26/16, dos libros que faltaban). Herramienta exacta de entonces:
~~~bash
"$PY" prepare-html-r05.py "$MIRROR" "$OUT" "$OUT/r05-stage"
~~~
Genera sources, manifest-additions.json, html-pages.json, controls.json; solo staging. Usa DOM lxml, conserva texto/tablas/tr/td/th/pre/code/img con conteos, excluye chrome/nav/scripts, URLs canónicas y anclas reales. Para otro libro: [R05 §6](../../../research/SKY-KNOWLEDGE01-INGESTION-PROCEDURE-R05-20261216.md) conserva receta: verificar PDF oficial idéntico/edición, extraer archivos del TOC, wget -x -P destino por URL y assets, validar SHA/TOC/anclas/controles positivos y negativos, DOM con cobertura real, preservar HTML original y decisión. Parametrizar solo selección de libro/raíz DOM/TOC/controles después de inspección y aprobación, reutilizar sections() del adaptador, no declarar validado para otras estructuras. No descargar otra vez libro existente. Sin URL/edición/ancla verificables o cobertura completa, REVIEW. HTML no tiene página PDF: citar URL+fragmento original y edición. 

## E. Añadir a QMD SIN reconstruir producción

### E1. Preparar exclusivamente los documentos nuevos admitidos

En CT270: crear un pilot-delta-<stamp> nuevo bajo ROOT/qmd usando prepare-qmd.py. ATTEMPTS contiene paths aprobados uno por SHA, no carpetas globales. La opción --review-fallbacks se usa también para enhanced OK porque genera selection.json, conserva artifact_stage/f2_status y valida reconstrucción nativa. No equivale a admisión. 

~~~bash
"$PY" -u "$BASE/prepare-qmd.py" --review-fallbacks "$DELTA" "${ATTEMPTS[@]}"
~~~

El resultado es un delta sin index.sqlite, con processor.mjs, manifest.json, selection.json, config/index.yml JSON, sources/<collection>/<prefixSHA24>-NNNN.json. Comprobar **igualdad exacta** de los SHA/stage/md_sha256/json_sha256/zip_sha256/attempt de selection.json con el registro humano B (no basta contar). El script emite baseline automático ante merge fallido; si es distinto de la selección aprobada, NO aplicar delta. Para ese caso, operador reutiliza el generador con selección explícita aprobada, conservando checks de fallbacks y el bloque de render/sharding SIN CAMBIOS; concretamente seleccionar md_path/json_path de merged o enhanced aprobados (o miembros ZIP originales solo con decisión específica), comprobar SHA de ambos contra decisión, page inventory exacto y render_markdown(MiddleJson.from_dict(data)).strip()==md elegido, luego el mismo agrupador paragraph_title, frontmatter y key doc-SHA24-ordinal, reconstrucción total exacta, shards <=500 y <8MiB. No alterar assessment, no falsear status ni relanzar F2. La parametrización de esta excepción en prepare-qmd.py todavía no existe y se debe implementar/probar acotadamente antes de encomendarla al agente. No admitir un baseline aislado de REVIEW por defecto.

### E2. Candidato separado basado en el índice ACTIVO

El principio probado en KNOWLEDGE09: conservar fuentes/keys y vectores existentes, copiar índice SQLite de forma consistente, aplicar solo cambios aprobados, usar update/embed nativos. El siguiente bloque parametrizado documenta el caso normal **append-only** (no borra ni reemplaza ningún documento existente; deriva de esa campaña, no se ha ejecutado aún sobre un PDF nuevo). Para reemplazo deliberado de la misma fuente, no usar a ciegas: conservar versión anterior, quitar solo de la copia los bundles pertenecientes al SHA (comprobar todos los keys), sustituir exclusivamente registros/selection de ese SHA, conservar los demás, comprobar que las eliminaciones exactas son las aprobadas, comparar vectores de hashes no cambiados; requiere operador y adaptación probada. No cambiar edición por similitud ni usar --force. Una inclusión ya presente, con mismo SHA/stage/huellas, es no-op sin candidato.

Operador CT270. Fijar OLD desde el entorno real (INDEX_PATH=OLD/index.sqlite y QMD_CONFIG_DIR=OLD/config), OUT nuevo pilot-approved-<stamp> bajo ROOT/qmd, DELTA de E1 aprobado. Confirmar que no hay otro escritor/admin de corpus, ni otros qmd update/embed; mantener producción en servicio. Conservar evidencia de aprobación y ruta de OLD, no mover OLD ni borrar fuentes. Verificar espacio (copia coherente, backups, SQLite temporal). Copiar configuraciones, no symlinks a fuentes editables, y SQLite mediante backup API. El bloque supone el esquema JSON real de prepare-qmd.py y de KNOWLEDGE09; si cambia, parar. Usar mismo usuario/permiso de servicio de OLD; no chown recursivo sobre ROOT general.

~~~bash
# En CT270 con OLD, OUT y DELTA elegidos/confirmados. Solo crea OUT.
"$PY" - "$OLD" "$OUT" "$DELTA" <<'PY'
import copy, hashlib, json, shutil, sqlite3, sys
from pathlib import Path
base = Path("/var/lib/skynet/knowledge/qmd").resolve()
old, out, delta = [Path(s).resolve() for s in sys.argv[1:]]
assert old.parent == out.parent == delta.parent == base
assert len({old, out, delta}) == 3 and out.name.startswith("pilot-approved-")
assert not out.exists() and old.is_dir() and delta.is_dir()
assert (old/"index.sqlite").is_file() and not (delta/"index.sqlite").exists()
def load(p): return json.loads(p.read_text())
def dump(p,v): p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+"\n")
def hashes(rows):
    assert isinstance(rows,list)
    d = {r["key"]:(r["collection"],r["sha256"]) for r in rows}
    assert len(d)==len(rows)
    return d
def validate_bundles(p,rows):
    actual={}
    for f in (p/"sources").rglob("*.json"):
        assert f.is_file() and not f.is_symlink() and f.parent.parent==p/"sources"
        raw=f.read_bytes()
        docs=json.loads(raw)["documents"]
        assert len(raw)<8*1024*1024 and 0<len(docs)<=500
        for d in docs:
            k=d["key"]
            assert k not in actual
            actual[k]=(f.parent.name,hashlib.sha256(d["markdown"].strip().encode()).hexdigest())
    assert actual==hashes(rows)
a,b=load(old/"manifest.json"),load(delta/"manifest.json")
sa,sb=load(old/"selection.json"),load(delta/"selection.json")
ac,bc=load(old/"config/index.yml"),load(delta/"config/index.yml")
assert b and not set(hashes(a)) & set(hashes(b))
prior={r["metadata"]["source_sha256"] for r in a}
new={r["metadata"]["source_sha256"] for r in b}
assert not prior & new and new=={s["source_sha256"] for s in sb}
assert set(s["stage"] for s in sb)<={"enhanced","merged"}
assert (old/"processor.mjs").read_bytes()==(delta/"processor.mjs").read_bytes()
validate_bundles(old,a)
validate_bundles(delta,b)
# Check native paths from both manifests before copying.
for p,c in ((old,ac),(delta,bc)):
    for name,col in c["collections"].items():
        assert Path(col["path"]).resolve()==p/"sources"/name
        assert col["pattern"]=="**/*.json"
        assert col["processor"]["command"]==["/usr/local/bin/node",str(p/"processor.mjs")]
# Verify all destination bundle names before writing new candidate.
for f in (delta/"sources").rglob("*.json"):
    assert not (old/f.relative_to(delta)).exists()
out.mkdir()
shutil.copytree(old/"sources",out/"sources")
shutil.copytree(old/"config",out/"config")
shutil.copy2(old/"processor.mjs",out/"processor.mjs")
# Old R05 provenance/archive stays intact. Preserve references, not mutable symlinks.
for f in (delta/"sources").rglob("*.json"):
    dest=out/f.relative_to(delta)
    dest.parent.mkdir(exist_ok=True)
    assert not dest.exists()
    shutil.copy2(f,dest)
conf=copy.deepcopy(ac)
for name,col in bc["collections"].items():
    if name not in conf["collections"]:
        conf["collections"][name]=copy.deepcopy(col)
    else:
        o=conf["collections"][name]
        assert o["pattern"]==col["pattern"]
        assert o["processor"]["version"]==col["processor"]["version"]
        assert o["processor"]["timeoutMs"]==col["processor"]["timeoutMs"]
for name,col in conf["collections"].items():
    col["path"]=str(out/"sources"/name)
    col["processor"]["command"]=["/usr/local/bin/node",str(out/"processor.mjs")]
dump(out/"config/index.yml",conf)
dump(out/"manifest.json",a+b)
dump(out/"selection.json",sa+sb)
dump(out/"base-generation.json",{"old":str(old),"delta":str(delta),"old_records":len(a),"new_records":len(b)})
validate_bundles(out,a+b)
with sqlite3.connect((old/"index.sqlite").as_uri()+"?mode=ro",uri=True) as src:
    with sqlite3.connect(out/"index.sqlite") as dst:
        src.backup(dst)
        assert dst.execute("PRAGMA quick_check").fetchall()==[("ok",)]
print("CANDIDATE_PREPARED",out,"UNCHANGED",len(a),"ADDED",len(b))
PY
chown -R skynet-qmd:skynet-qmd "$OUT"
~~~

Guardar copia del índice anterior en OLD y backup pre-update (SQLite API, no copiar DB con WAL); debe haber una base estable para comparación. Si falla el bloque, OUT incompleto no se sirve: conservar diagnóstico, reanudar solo con comprobación explícita o crear nuevo candidato; nunca reutilizar parcialmente a ciegas. El hash de manifest antiguo y estado de servicio deben seguir siendo los esperados al promover. El candidato conserva manifest.artifact de fuentes existentes (incluido R05) que referencia evidencia histórica: no eliminar generaciones ni espejos.

### E3. QMD update aislado y gate exacto

En CT270, cargar env de servicio y cambiar solo rutas en subshell: 
~~~bash
(
set -Eeuo pipefail
set -a
. /etc/skynet/knowledge/qmd.env
set +a
test "$INDEX_PATH" != "$OUT/index.sqlite"
test "$QMD_CONFIG_DIR" != "$OUT/config"
export INDEX_PATH="$OUT/index.sqlite"
export QMD_CONFIG_DIR="$OUT/config" XDG_CONFIG_HOME="$OUT/config"
export QMD_FORCE_CPU=1 QMD_EMBED_PARALLELISM=2
unset QMD_LLAMA_GPU
cd "$OUT"
qmd() { runuser -u skynet-qmd -- /usr/local/bin/node /opt/skynet/qmd/app/node_modules/@tobilu/qmd/dist/cli/qmd.js "$@"; }
qmd update
qmd status | tee "$OUT/status-lexical.txt"
)
~~~

Gate exacto empleado en campaña (sin modificar SQLite):
~~~bash
"$PY" - "$OUT" <<'PY'
import hashlib,json,sqlite3,sys
from pathlib import Path
p=Path(sys.argv[1])
rows=json.loads((p/"manifest.json").read_text())
want={r["key"]:(r["collection"],r["sha256"]) for r in rows}
assert len(want)==len(rows)
got={}
with sqlite3.connect((p/"index.sqlite").as_uri()+"?mode=ro",uri=True) as db:
    for path,col,body in db.execute("SELECT d.path,d.collection,c.doc FROM documents d JOIN content c ON c.hash=d.hash WHERE d.active=1"):
        key=Path(path).name
        assert key not in got
        got[key]=(col,hashlib.sha256(body.strip().encode()).hexdigest())
    assert db.execute("PRAGMA quick_check").fetchall()==[("ok",)]
assert got==want,(len(got),len(want))
print("QMD_LEXICAL_INTEGRITY_OK",len(got))
PY
~~~

Antes de embed, comparar registros vectoriales de OLD/base backup contra OUT. Para append-only, todas las filas anteriores de content_vectors deben seguir presentes, con mismo contenido, y los BLOB binarios de vectores por rowid intactos. Índice nativo puede contener chunks por hash, no confundir vectores con documentos; el criterio no es número de filas solamente. El gate final se repite una vez tras embed (véase F). Si update genera pérdida/cambio inesperado, no ejecutar embed para enmascarar; conservar candidato, investigar rutas/config SQLite nativas, no editar tablas ni QMD engine.

## F. Embedding incremental en ventana GPU K31

QMD query/ingesta pequeña CPU P2 según capacidad autorizada; para bulk GPU usar K31 EmbeddingGemma-300M-Q8_0, SHA b5ce9d77a3fc4b3b39ccb5643c36777911cc4eb46a66962eadfa3f5f60490d63, Vulkan P1, NO TEI, no benchmark. Normal MCP sigue CPU P2. El [wrapper validado de campaña](qmd-embed-k31-20261223.sh) tiene OUT=pilot-approved-20261223-092158, backup-pre-r05, r05-stage y asserts 122490/6608: **no ejecutarlo contra la producción actual ni modificar solo OUT**. Para nueva campaña, operador usa copia versionada derivada con OUT explícito autorizado y estos reemplazos bien definidos (executor general todavía no validado):
- OUT debe canónico bajo ROOT/qmd/pilot-*, distinto del INDEX_PATH/QMD_CONFIG_DIR productivo; verificar identidad CTs, modelo SHA, config/sources/manifest, status total = len(manifest), base SHA y copia consistente previa de índice. Sustituir checks de rutas R05 y conteos fijos por manifiesto y snapshot OLD, sin quitar gates. No exigir HTML para un PDF nuevo.
- Probar que todos los hashes activos completos vs pendientes se cuentan con el estado nativo status (MCP status informa Needs embedding). Corroborar por SQLite: distinct d.hash WHERE d.active=1, unir content_vectors por hash del mismo modelo/fingerprint; agrupar seq y total_chunks, exigir para cada hash secuencias únicas completas y total_chunks consistente, comprobar valores y geometría nativa; si esquema/version difiere, detener y verificar, no inventar SQL sobre tabla virtual. No considerar COUNT(*) global suficiente. Si cero pendientes, terminar sin parar Basalt.
- Conservar lógica host lock exclusivo, preflight de jobs, dispositivos y Vulkan como skynet-qmd, health loaded:model qwen4-base, nvidia-smi sin otra carga; backup consistente de OUT/index.sqlite + sources/config/manifest/selection/processor. No contender con otro trabajo GPU. Wrapper se ejecuta en prxsky1 bajo systemd-run de nombre único, job CT270 con RemainAfterExit/TimeoutStopSec120 y restore en EXIT/TERM/INT. No envolver qmd directamente fuera de este control.
- Parar únicamente skynet-inference.service CT272, esperar VRAM <=1024 MiB y ausencia de procesos de computación ajenos; si falla, abortar/restaurar sin parar CT270. CT270 job autorizado usa:
~~~bash
set -a
. /etc/skynet/knowledge/qmd.env
set +a
export INDEX_PATH="$OUT/index.sqlite"
export QMD_CONFIG_DIR="$OUT/config" XDG_CONFIG_HOME="$OUT/config"
unset QMD_FORCE_CPU
export QMD_LLAMA_GPU=vulkan QMD_EMBED_PARALLELISM=1
export VK_DRIVER_FILES=/usr/share/vulkan/icd.d/nvidia_icd.json
export NO_COLOR=1
cd "$OUT"
qmd() { runuser -u skynet-qmd -- /usr/local/bin/node /opt/skynet/qmd/app/node_modules/@tobilu/qmd/dist/cli/qmd.js "$@"; }
qmd embed --timeout 120
qmd status | tee "$OUT/status-post-k31.txt"
~~~
- Host monitoriza unidad CT270 (Result, ExecMainStatus, ActiveState/SubState), journal, vram/util y proceso Node. GPU observada, no fallback CPU, sin actividad 600s → detener solo job propio y conservar avance/diagnóstico. No reiniciar embed por cada poll. Al acabar, comprobar que no queda escritor embed/update, cancelar únicamente unidad propia si necesario, esperar GPU libre, restaurar Basalt, health loaded true y /v1/models, nvidia-smi confirma dueño Basalt. Si no puede verificar liberación o restauración, incidencia crítica y operador; no iniciar a ciegas. En caso de señal/SSH desconectada, reconciliar systemd y estado antes de actuar. El bug anterior de typo pct exec 270 --/opt fue corregido: siempre espacio tras --. El RC del wrapper no sustituye al estado nativo.
- Gate de vectores: comparar OLD/backup precedente (read-only consistente) y OUT con SQLite extension nativa ya instalada; localizar vec0.so exclusivamente en /opt/skynet/qmd/app/node_modules (find de módulos sqlite-vec), verificar extensión de versión efectiva, cargar en sqlite3 Python mediante enable_load_extension(True), load_extension(path), y deshabilitar inmediatamente. No descargar extensión nueva ni editar SQLite. Para append-only, ejecutar este patrón probado de comprobación binaria y de metadatos:
~~~python
# olddb y newdb son conexiones read-only con sqlite-vec instalado y cargado.
rows = list(olddb.execute("SELECT rowid,* FROM vectors_by_collection"))
for row in rows:
    assert newdb.execute("SELECT rowid,* FROM vectors_by_collection WHERE rowid=?", (row[0],)).fetchone() == row
prior=set(olddb.execute("SELECT * FROM content_vectors"))
assert prior <= set(newdb.execute("SELECT * FROM content_vectors"))
assert newdb.execute("PRAGMA quick_check").fetchall()==[("ok",)]
print("BINARY_VECTORS_PRESERVED",len(rows))
~~~
  En el primer append fueron 6608 preservados; NO usar número fijo en futuro. Para reemplazos solo comparar hashes/filas realmente inalterados (requiere verificar mapeo nativo vector_rows/collection y no asumir schema); si se modifica layout de slots sin perder vectores, demostrar igualdad por identidad nativa, no suprimir la prueba. Validar contenidos completos, 0 pendientes, vectores existentes preservados, SQLite quick_check, native status total=manifest exacto. No ejecutar embed -f, no cambiar modelos. Registrar recuentos, tiempos, estado GPU y restauración.

### F1. Comprobaciones numéricas de cobertura y vectores (QMD 2.9.0)

El cálculo requiere el schema de content_vectors constatado en KNOWLEDGE09 (hash, seq, pos, model, embed_fingerprint, total_chunks, embedded_at). Determinar modelo/fingerprint exactos del índice base: consultar SELECT model,embed_fingerprint,COUNT(*) FROM content_vectors GROUP BY model,embed_fingerprint en copia de solo lectura y cotejar modelo pin/nativo de Aceptación y status. No inventar el literal model ni utilizar un grupo incompatible. Si varios fingerprints, resolver la discrepancia antes de comparar. Fijarlos como MODEL y FINGERPRINT en el bloque; pasar OUT. Se ejecuta antes de reservar GPU y tras terminar, no polling agresivo. Gate de completitud suplementario a status, que comprueba todos los hashes activos y secuencias continuas (no presupone inicio 0/1).

~~~bash
"$PY" - "$OUT" "$MODEL" "$FINGERPRINT" <<'PY'
import sqlite3,sys
from pathlib import Path
p=Path(sys.argv[1])
model,fp=sys.argv[2:]
with sqlite3.connect((p/"index.sqlite").as_uri()+"?mode=ro",uri=True) as db:
    cols={r[1] for r in db.execute("PRAGMA table_info(content_vectors)")}
    assert {"hash","seq","pos","model","embed_fingerprint","total_chunks","embedded_at"}<=cols
    active={r[0] for r in db.execute("SELECT DISTINCT hash FROM documents WHERE active=1")}
    assert None not in active
    complete=set()
    for h,n,unique,lo,hi,nt,minc,maxc in db.execute(
        "SELECT hash,COUNT(*),COUNT(DISTINCT seq),MIN(seq),MAX(seq),COUNT(total_chunks),MIN(total_chunks),MAX(total_chunks) "
        "FROM content_vectors WHERE model=? AND embed_fingerprint=? GROUP BY hash",(model,fp)):
        if n>0 and n==unique==nt==minc==maxc and lo is not None and hi-lo+1==n:
            complete.add(h)
    done=active & complete
    print("CONTENIDOS_TOTALES",len(active))
    print("CONTENIDOS_COMPLETOS",len(done))
    print("CONTENIDOS_PENDIENTES",len(active-done))
    print("VECTOR_RECORDS",db.execute("SELECT COUNT(*) FROM content_vectors").fetchone()[0])
    assert db.execute("PRAGMA quick_check").fetchall()==[("ok",)]
PY
~~~

Con el resultado, antes de GPU no detener Basalt si 0 pendientes y status coincide; tras GPU exigir ambos 0. Si falta un chunk, no promover. Para pre/post comparación binaria append-only, fijar VECEXT a la extensión vec0 del paquete sqlite-vec realmente instalado: buscar con find /opt/skynet/qmd/app/node_modules -name vec0.so (o nombre real del módulo de la versión), verificar procedencia; si varias, elegir la que usa el runtime QMD tras comprobación, no adivinar. PREVDB ruta absoluta SQLite consistente del corpus base; nunca comparar con backup de campaña equivocada. En CT270, como operador autorizado:

~~~bash
"$PY" - "$PREVDB" "$OUT/index.sqlite" "$VECEXT" <<'PY'
import sqlite3,sys
from pathlib import Path
old,new,ext=map(Path,sys.argv[1:])
assert ext.resolve().is_relative_to(Path("/opt/skynet/qmd/app/node_modules").resolve())
def connect(p):
    db=sqlite3.connect(p.resolve().as_uri()+"?mode=ro",uri=True)
    db.enable_load_extension(True)
    db.load_extension(str(ext.resolve()))
    db.enable_load_extension(False)
    return db
with connect(old) as a, connect(new) as b:
    prior=set(a.execute("SELECT * FROM content_vectors"))
    current=set(b.execute("SELECT * FROM content_vectors"))
    assert prior<=current,"Vector metadata changed"
    n=0
    for row in a.execute("SELECT rowid,* FROM vectors_by_collection"):
        assert b.execute("SELECT rowid,* FROM vectors_by_collection WHERE rowid=?",(row[0],)).fetchone()==row
        n+=1
    assert n==len(prior),"Unexpected base row mapping; inspect native schema"
    assert b.execute("PRAGMA quick_check").fetchall()==[("ok",)]
    print("BINARY_VECTORS_PRESERVED",n,"FINAL_VECTOR_RECORDS",len(current))
PY
~~~

El criterio de igualdad por rowid y número de filas corresponde al caso append-only validado en KNOWLEDGE09; si cambia distribución interna no concluir pérdida semántica sin evidencia, pero no promover mientras no se demuestre preservación por identidad/hash. No comparar únicamente shadow tables después de append: pueden crecer aunque vectores anteriores estén intactos. 

## G. Recuperación documental y aceptación antes de publicación

En candidato aislado, configuración CPU P2 de E3, qmd search exacto con -c colección -n 3; qmd get '#docid' (o URI devuelta), qmd vsearch solo cuando aporte evidencia. Comprobar documento nuevo por identificador técnico, pregunta natural, tabla/continuidad/código si pertinente, referencias reales (nombre/version, SHA, section, pdf_index+1 = página física, HTML URL+anchor). Registrar control positivo y negativo nuevo, y regresión acotada de fuente intacta del mismo producto/versión. Elegir controles existentes de [ACCEPTANCE](ACCEPTANCE-20261223.md), no repetir todos en cada PDF salvo cambio de pipeline. Ejemplos V$ROLLSTAT 19 columnas/WRITES, V$UNDOSTAT 21 columnas, pg_stat_activity query_start/xact_start, SOA getUnsuccessfulHCResultReport #296656, DG tabla 14-1 #7ca340. No inferir cobertura por score; no inventar páginas ni citar otra versión. Vsearch PG natural top3 fue mejorable; lex-first por colección, get/multi_get reales, no volver a reentrenar ni forzar web. Negativo: identificador único inexistente, lex exacta sin evidencia, comprobar razonablemente y abstenerse; no declarar universalmente inexistente. 
La promoción exige aprobación humana sobre cuerpo, referencias, conteos, cuarentenas y rollback. Si falla un gate, preservar candidato y producción, informe del punto exacto. No presentar una muestra como validación exhaustiva.

## H. Promoción con rollback, receta que funcionó en KNOWLEDGE09

Operador CT270, OLD y OUT fijados como E; no tocar inference/Basalt ni SKYDEV, no mover directorios ni copiar un DB vivo con WAL. Verificar que la base productiva no cambió desde B/E. Backup nuevo de env/config anterior y SQLite API; conservar generaciones anteriores y referencias de artefactos. Confirmar ownership candidato y servicio. Trabajar bajo Bash set -Eeuo pipefail. Este patrón reproduce los gates probados; las rutas/backup son parámetros dinámicos, no usar STAMP anterior del cierre.

~~~bash
ENV=/etc/skynet/knowledge/qmd.env
UNIT=skynet-qmd-mcp.service
BACKUP="/var/lib/skynet/knowledge/qmd/promotion-backup-$STAMP"
systemctl is-active --quiet "$UNIT"
grep -Fxq "INDEX_PATH=$OLD/index.sqlite" "$ENV"
grep -Fxq "QMD_CONFIG_DIR=$OLD/config" "$ENV"
grep -Fxq "XDG_CONFIG_HOME=$OLD/config" "$ENV"
grep -Fxq "QMD_FORCE_CPU=1" "$ENV"
grep -Fxq "QMD_EMBED_PARALLELISM=2" "$ENV"
test "$OLD" != "$OUT"
runuser -u skynet-qmd -- test -w "$OUT/index.sqlite"
runuser -u skynet-qmd -- test -r "$OUT/config/index.yml"
test ! -e "$BACKUP"
install -d -m 0700 "$BACKUP"
cp -a "$ENV" "$BACKUP/qmd.env"
cp -a "$OLD/config" "$BACKUP/config"
"$PY" - "$OLD" "$BACKUP" <<'PY'
import sqlite3,sys
from pathlib import Path
old,b=map(Path,sys.argv[1:])
with sqlite3.connect((old/"index.sqlite").as_uri()+"?mode=ro",uri=True) as src:
    with sqlite3.connect(b/"index.sqlite") as dst:
        src.backup(dst)
        assert dst.execute("PRAGMA quick_check").fetchall()==[("ok",)]
print("PRODUCTION_BACKUP_OK")
PY
wait_qmd() {
    local pid i
    for ((i=0;i<60;i++)); do
        pid=$(systemctl show "$UNIT" -p MainPID --value)
        if [[ "$pid" =~ ^[1-9][0-9]*$ ]] &&
           systemctl is-active --quiet "$UNIT" &&
           ss -H -lntp 'sport = :8181' | grep -F "pid=$pid," >/dev/null; then
            echo "QMD_READY PID=$pid"
            return 0
        fi
        sleep 2
    done
    return 1
}
CHANGED=0
rollback() {
    local rc=$?
    trap - EXIT INT TERM
    if (( rc != 0 && CHANGED == 1 )); then
        if cp -a "$BACKUP/qmd.env" "$ENV" && systemctl restart "$UNIT" && wait_qmd; then
            echo "ROLLBACK_OK: verificar entorno previo y MCP"
        else
            echo "CRITICAL: ROLLBACK_REQUIERE_REVISION"
        fi
    fi
    exit "$rc"
}
trap rollback EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
TMP=$(mktemp /etc/skynet/knowledge/qmd.env.XXXXXX)
cp -a "$ENV" "$TMP"
sed -i -e "s|^INDEX_PATH=.*|INDEX_PATH=$OUT/index.sqlite|" \
       -e "s|^QMD_CONFIG_DIR=.*|QMD_CONFIG_DIR=$OUT/config|" \
       -e "s|^XDG_CONFIG_HOME=.*|XDG_CONFIG_HOME=$OUT/config|" "$TMP"
CHANGED=1
mv -f "$TMP" "$ENV"
systemctl restart "$UNIT"
wait_qmd
PID=$(systemctl show "$UNIT" -p MainPID --value)
"$PY" - "$PID" "$OUT" <<'PY'
import subprocess,sys
pid,out=sys.argv[1:]
raw=subprocess.check_output(["runuser","-u","skynet-qmd","--","cat",f"/proc/{pid}/environ"])
env=dict(s.split(b"=",1) for s in raw.split(b"\0") if b"=" in s)
for k,v in {"INDEX_PATH":out+"/index.sqlite","QMD_CONFIG_DIR":out+"/config","XDG_CONFIG_HOME":out+"/config","QMD_FORCE_CPU":"1","QMD_EMBED_PARALLELISM":"2"}.items():
    assert env.get(k.encode())==v.encode(),k
assert b"QMD_LLAMA_GPU" not in env
print("PRODUCTION_ENV_OK")
PY
# A CONTINUACION, en este mismo shell con trap activo, ejecutar el test MCP H1
# con variables del control aprobado; no dar por completada la promoción aquí.
~~~

**No ejecutar H como bloque aislado y dar éxito sin H1.** El trap debe cubrir H1. En KNOWLEDGE09 el primer intento leyó /proc demasiado pronto y rollback pasó; la espera efectiva del puerto por PID corrigió el problema. No confiar solo en is-active Type=simple.

### H1. MCP real en servicio productivo, dentro del mismo bloque

Fijar CONTROL_COLLECTION, CONTROL_TERM (identificador exacto), CONTROL_URI (recuperado y comprobado en candidato), CONTROL_EXPECTED (cadena concreta esperada en documento), CONTROL_SOURCE (nombre del PDF o URL exacta); usar control de fuente nueva y opcionalmente uno antiguo. Endpoint DNS interno documentado, verificar desde entorno autorizado que resuelve CT270, sin usar proxy externo. Script HTTP MCP stdlib, JSON/SSE validado en promoción anterior; adaptar únicamente los valores del control. 

~~~bash
"$PY" - "$CONTROL_COLLECTION" "$CONTROL_TERM" "$CONTROL_URI" "$CONTROL_EXPECTED" "$CONTROL_SOURCE" <<'PY'
import json,sys,urllib.request
collection,term,uri,expected,source=sys.argv[1:]
assert all((collection,term,uri,expected,source))
url="http://skynet-knowledge.pika.com.es:8181/mcp"
headers={"Content-Type":"application/json","Accept":"application/json, text/event-stream"}
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
def rpc(method,params=None,i=None):
    msg={"jsonrpc":"2.0","method":method}
    if params is not None: msg["params"]=params
    if i is not None: msg["id"]=i
    req=urllib.request.Request(url,data=json.dumps(msg).encode(),headers=headers,method="POST")
    with opener.open(req,timeout=90) as response:
        session=response.headers.get("Mcp-Session-Id")
        if session: headers["Mcp-Session-Id"]=session
        if i is None: return
        if "text/event-stream" in response.headers.get("Content-Type",""):
            for line in response:
                if line.startswith(b"data:"):
                    result=json.loads(line[5:].strip())
                    if result.get("id")==i: break
            else: raise RuntimeError("Sin resultado SSE")
        else: result=json.load(response)
        assert "error" not in result,result
        data=result["result"]
        assert not data.get("isError"),data
        return data
init=rpc("initialize",{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"skynet-production-check","version":"1.0"}},1)
headers["MCP-Protocol-Version"]=init["protocolVersion"]
rpc("notifications/initialized")
assert {"query","get","status"} <= {t["name"] for t in rpc("tools/list",{},2)["tools"]}
q=rpc("tools/call",{"name":"query","arguments":{"searches":[{"type":"lex","query":term}],"collections":[collection],"intent":"Verify approved production retrieval","rerank":False,"limit":5}},3)
# MCP result may use relative path without qmd:// prefix; compare exact suffix.
assert uri.removeprefix("qmd://") in json.dumps(q,ensure_ascii=False),q
g=rpc("tools/call",{"name":"get","arguments":{"file":uri}},4)
s=json.dumps(g,ensure_ascii=False)
assert expected in s and source in s
print("MCP_PRODUCTION_QUERY_GET_REFERENCE_OK")
PY
echo "QMD_PRODUCTION_PROMOTED $OUT ROLLBACK=$BACKUP"
~~~

Si falla el gate, trap restaura env previo, reinicia unidad y espera listener. Tras rollback verificar entorno OLD, MCP previo y query/get del corpus anterior; si no hay evidencia, declarar incidente. Si tras H1 la prueba de usuarios falla por corpus/config, revertir manualmente desde BACKUP/qmd.env (cp -a, systemctl restart UNIT, wait_qmd, verificar entorno y MCP); conservar candidato para diagnóstico. No borrar viejo índice/backup. Si solo el comportamiento de agente es mejorable, documentarlo sin confundir con fallo del índice, decisión de operador.

## I. Entrega y registro

Consumidores Henry CT274 y Open WebUI CT276, sesión nueva normal, pregunta natural (fuente nueva, versión específica, referencia exacta; negativo no inventar) y revisión de export de tool calls: query/get reales y fuente. No basta initialize o respuesta correcta por conocimiento interno. No pegar respuesta esperada en prompt. No tocar skills/prompts/config clientes ni hacer grep en terminal equivocado para disimular un fallo. Probar Basalt health loaded=true y qwen4-base, GPU normal. No repetir benchmark previo. 
Entregar informe: campaña/commit, fuentes recibidas/duplicadas/omitidas/admitidas/REVIEW, etapas y hashes, página/URL y evidencia, delta y total, vectores nuevos/del total/preservados binariamente, 0 pendientes o motivo de pendiente, tiempo por etapa, GPU restore, backup/rollback y rutas efectivas, tests query/get/cliente, limitaciones y próxima acción. Registrar en Git CURRENT_STATE, ROADMAP y documento de campaña saneado (sin credenciales/PDF privados/logs que contengan texto privado). Determinar si ya se cerró la campaña o solo una etapa. No escribir PASS donde solo se propuso. 
Para INGESTION-AUTO01: después de resolver disciplina de Henry/UI, convertir únicamente los pasos manuales necesarios en herramientas/versioned wrappers con permisos acotados, sin cambiar motores; prueba real con documento nuevo, repetición idéntica no-op sin GPU, un REVIEW aislado y recuperación de interrupción, aprobación/promotion/rollback. Verificar en entorno autorizado y no modificar SKYDEV durante trabajo de documentación. No confundir este anexo con ejecutor desplegado. Las recetas parametrizadas E2/H1 y adaptación general F requieren validación con nueva campaña, incluida preservación de vectores y paths; si alguna falla, documentar el fallo y corregir acotadamente, no volver a investigar toda la pila.

## J. Verificación de esta documentación

23/12/2026: 26 snippets Bash/Python/JSON (incluye Python anidado) con sintaxis verificada localmente y ejercicio sintético del ensamblado E2: dos fuentes disjuntas, copia SQLite consistente, manifest/config reconstruidos, original intacto, rechazo de entrada duplicada. No ejecución de QMD, MinerU, GPU o servicios ni acceso privilegiado al host durante esta documentación. Las etapas y gates específicos de KNOWLEDGE09 sí tienen evidencia real en ACCEPTANCE-20261223; fórmulas parametrizadas, paths nuevos y nueva campaña todavía requieren acceptance real. No presentar esa prueba sintética como cobertura completa, ni ejecutar todos estos bloques ciegamente.
