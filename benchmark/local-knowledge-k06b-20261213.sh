#!/usr/bin/env bash
set -Eeuo pipefail
LAB=/opt/skynet-qmd-lab-v1
SRC=/opt/skynet-library-lab-v1
export PATH="$LAB/runtime/node-v24.24.0-linux-x64/bin:$PATH"
export XDG_CONFIG_HOME="$LAB/config"
export XDG_CACHE_HOME="$LAB/cache"
export QMD_CONFIG_DIR="$LAB/config/qmd"
export QMD_FORCE_CPU=1
QMD="$LAB/app/node_modules/.bin/qmd"
cd "$LAB"
"$QMD" --version
# Separate derived copies; preserve original full-text library and K06 collections.
DEST="$LAB/pages-v1"
if [ ! -d "$DEST" ]; then
    python3 - "$SRC" "$DEST" <<'PY'
from pathlib import Path
import hashlib,json,re,sys
src,dst=map(Path,sys.argv[1:])
stage=dst.with_name(dst.name+".stage")
stage.mkdir(mode=0o700,exist_ok=False)
names={
 "pg18-pages":["postgresql_18.7_documentation.txt"],
 "ora19-pages":["oracle-db_19c_reference_E96196-45.txt","oracle-db_19c_error-messages_E95938-07.txt","oracle-db_19c_administrators-guide_E96348-21.txt"]
}
limit=180000
manifest=[]
for collection,files in names.items():
    folder=stage/collection
    folder.mkdir()
    for name in files:
        p=src/name
        raw=p.read_text(encoding="utf-8")
        matches=list(re.finditer(r"(?m)^===== PDF PAGE INDEX (\d+) =====$",raw))
        assert matches and [int(m.group(1)) for m in matches]==list(range(len(matches))),name
        pages=[raw[m.start():(matches[i+1].start() if i+1<len(matches) else len(raw))] for i,m in enumerate(matches)]
        pages[0]=raw[:matches[0].start()]+pages[0]
        assert "".join(pages)==raw,name
        # Preserve every page; one-page overlap at boundaries, no sub-page splitting.
        start=0
        count=0
        while start<len(pages):
            end=start
            size=0
            while end<len(pages) and size+len(pages[end])<=limit:
                size+=len(pages[end])
                end+=1
            assert end>start,(name,start,"oversized page")
            body="".join(pages[start:end])
            out=folder/f"{p.stem}__p{start:05d}-{end-1:05d}.txt"
            out.write_text(body,encoding="utf-8")
            manifest.append(dict(collection=collection,source=name,part=out.name,first_page=start,last_page=end-1,chars=len(body),bytes=out.stat().st_size,sha256=hashlib.sha256(out.read_bytes()).hexdigest()))
            count+=1
            if end==len(pages): break
            start=max(start+1,end-1)
        print(name,"pages",len(pages),"parts",count,flush=True)
(stage/"manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
stage.rename(dst)
PY
fi
# Validate all derivatives and page coverage on each run.
python3 - "$DEST" "$SRC" <<'PY'
from pathlib import Path
import hashlib,json,sys
d,s=map(Path,sys.argv[1:])
m=json.loads((d/"manifest.json").read_text())
original={r["text"]:r for r in json.loads((s/"manifest.json").read_text())}
coverage={}
for r in m:
    p=d/r["collection"]/r["part"]
    assert hashlib.sha256(p.read_bytes()).hexdigest()==r["sha256"]
    assert r["chars"]<=180000
    coverage.setdefault(r["source"],set()).update(range(r["first_page"],r["last_page"]+1))
assert len(coverage)==4
for k,v in coverage.items(): assert v==set(range(original[k]["pages"])),k
print("PAGE COVERAGE PASS",len(m),"parts")
PY
for c in pg18-pages ora19-pages; do
    if "$QMD" collection show "$c" >/dev/null 2>&1; then
        echo "Existing collection $c"
    else
        "$QMD" collection add "$DEST/$c" --name "$c" --mask "*.txt"
    fi
done
"$QMD" status
mkdir -p "$LAB/results/k06b"
probe() {
    local id="$1" collection="$2" query="$3"
    echo "========== $id : $query =========="
    time "$QMD" search "$query" -c "$collection" --json -n 5 | tee "$LAB/results/k06b/$id.json"
}
probe Q01 ora19-pages 'ORA-01552'
probe Q02 ora19-pages 'V$ROLLSTAT'
probe Q03 pg18-pages 'MVCC'
probe Q04 pg18-pages 'concurrent readers writers row versions'
probe Q05 pg18-pages 'VACUUM FULL'
probe Q06 ora19-pages 'ORA-99999'
echo "===== EXISTING EMBEDDING SERVICE: READ-ONLY CHECK ====="
curl -fsS --max-time 5 http://192.168.0.171:6381/info || true
echo
echo "===== K06B FINISHED ====="
