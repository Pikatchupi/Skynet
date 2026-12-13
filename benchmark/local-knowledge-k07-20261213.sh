#!/usr/bin/env bash
set -Eeuo pipefail
LAB=/opt/skynet-qmd-lab-v1
PILOT="$LAB/k07-vector"
SRC="$LAB/pages-v1/pg18-pages"
export PATH="$LAB/runtime/node-v24.24.0-linux-x64/bin:$PATH"
export XDG_CONFIG_HOME="$PILOT/config"
export XDG_CACHE_HOME="$PILOT/cache"
export QMD_CONFIG_DIR="$PILOT/config/qmd"
export QMD_FORCE_CPU=1
QMD="$LAB/app/node_modules/.bin/qmd"
mkdir -p "$PILOT"/{config/qmd,cache,docs,results}
cd "$PILOT"
"$QMD" --version
echo "===== TEI OPENAI API PREFLIGHT ====="
python3 - "$PILOT" <<'PY'
import json,sys,urllib.request,urllib.parse,math
from pathlib import Path
p=Path(sys.argv[1])
base="http://192.168.0.171:6381"
def get(url):
    with urllib.request.urlopen(url,timeout=20) as r: return json.load(r)
info=get(base+"/info")
assert info["model_id"]=="/opt/tei/models/bge-m3",info
def embed(model):
    data=json.dumps({"model":model,"input":["concurrent database readers and writers","old row versions and snapshots"],"encoding_format":"float"}).encode()
    req=urllib.request.Request(base+"/v1/embeddings",data=data,headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(req,timeout=30) as r: return json.load(r)
r=embed(info["model_id"])
model=r.get("model")
assert isinstance(model,str) and model, "No model echoed"
if model!=info["model_id"]: r=embed(model)
assert r["model"]==model, "Model echo mismatch"
assert sorted(x["index"] for x in r["data"])==[0,1]
for x in r["data"]:
    v=x["embedding"]
    assert len(v)==1024 and all(math.isfinite(a) for a in v) and any(v)
uri=base+"/v1#"+urllib.parse.quote(model,safe="/-_.")
(p/"tei-preflight.json").write_text(json.dumps({"info":info,"model_echo":model,"dimensions":1024,"uri":uri},indent=2))
# JSON is valid YAML, avoids editing the K06 index configuration.
cfg={"models":{"embed":uri,"embedOptions":{"revision":"tei-bge-m3-1.8.2"}},"collections":{"pg18-pilot":{"path":str(p/"docs"),"pattern":"*.txt"}}}
f=p/"config/qmd/index.yml"
if f.exists():
    assert json.loads(f.read_text())==cfg,"Existing config differs; stop"
else:
    f.write_text(json.dumps(cfg,indent=2)+"\n")
print("TEI COMPATIBLE",model,"dimensions=1024",uri)
PY
# Deliberately small controlled set: K06B relevant and competing results,
# plus maintenance section. Same scope for lexical and vector; not a full-corpus benchmark.
for range in 00515-00580 00580-00638 00809-00865 00865-00934 00934-01000 02231-02303 02593-02655 02655-02718; do
    f="postgresql_18.7_documentation__p${range}.txt"
    test -f "$SRC/$f"
    cp "$SRC/$f" "$PILOT/docs/$f"
done
test "$(find "$PILOT/docs" -maxdepth 1 -name '*.txt' | wc -l)" -eq 8
"$QMD" update
"$QMD" status
echo "===== SAME-SCOPE LEXICAL ====="
QUERY='concurrent readers writers row versions'
"$QMD" search "$QUERY" -c pg18-pilot --json -n 5 | tee "$PILOT/results/lex.json"
echo "===== BOUNDED REMOTE EMBEDDING ====="
time "$QMD" embed --timeout 5
"$QMD" status
echo "===== PURE VECTOR: NO EXPANSION OR RERANK ====="
time "$QMD" query "vec: $QUERY" --no-rerank -c pg18-pilot --json -n 5 | tee "$PILOT/results/vec-en.json"
time "$QMD" query 'vec: Cómo permite PostgreSQL que lectores y escritores trabajen concurrentemente sin ver cambios no confirmados y cuándo elimina las versiones antiguas de las filas' --no-rerank -c pg18-pilot --json -n 5 | tee "$PILOT/results/vec-es.json"
echo "===== K07 FINISHED (inspect embedding coverage and results) ====="
