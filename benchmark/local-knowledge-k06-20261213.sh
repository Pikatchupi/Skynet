#!/usr/bin/env bash
set -Eeuo pipefail
LAB=/opt/skynet-qmd-lab-v1
SRC=/opt/skynet-library-lab-v1
NODE=v24.24.0
mkdir -p "$LAB"/{runtime,app,config,cache,downloads,results,docs/postgresql18,docs/oracle19}
test "$(uname -m)" = x86_64
FILE="node-${NODE}-linux-x64.tar.xz"
URL="https://nodejs.org/dist/${NODE}"
if [ ! -x "$LAB/runtime/node-${NODE}-linux-x64/bin/node" ]; then
    cd "$LAB/downloads"
    curl -fL --retry 3 "$URL/$FILE" -o "$FILE"
    curl -fL --retry 3 "$URL/SHASUMS256.txt" -o SHASUMS256.txt
    grep "  ${FILE}$" SHASUMS256.txt | sha256sum -c -
    tar -xJf "$FILE" -C "$LAB/runtime"
fi
export PATH="$LAB/runtime/node-${NODE}-linux-x64/bin:$PATH"
export XDG_CONFIG_HOME="$LAB/config"
export XDG_CACHE_HOME="$LAB/cache"
export QMD_CONFIG_DIR="$LAB/config/qmd"
export npm_config_cache="$LAB/cache/npm"
export QMD_FORCE_CPU=1
cd "$LAB"
node --version
npm --version
QMD="$LAB/app/node_modules/.bin/qmd"
if [ ! -x "$QMD" ]; then
    VERSION=$(npm view @tobilu/qmd version)
    echo "INSTALL QMD $VERSION"
    npm install --prefix "$LAB/app" --save-exact "@tobilu/qmd@$VERSION"
fi
"$QMD" --version
cp "$SRC/postgresql_18.7_documentation.txt" "$LAB/docs/postgresql18/"
cp "$SRC/oracle-db_19c_reference_E96196-45.txt" "$SRC/oracle-db_19c_error-messages_E95938-07.txt" "$SRC/oracle-db_19c_administrators-guide_E96348-21.txt" "$LAB/docs/oracle19/"
echo "===== ACTUAL FILE SIZES ====="
find "$LAB/docs" -name '*.txt' -printf '%s %p\n' | sort -nr
for c in postgresql18 oracle19; do
    if "$QMD" collection show "$c" >/dev/null 2>&1; then
        echo "Existing collection $c"
    else
        "$QMD" collection add "$LAB/docs/$c" --name "$c" --mask "*.txt"
    fi
done
"$QMD" status
"$QMD" ls postgresql18
"$QMD" ls oracle19
probe() {
    local id="$1" collection="$2" query="$3"
    echo "========== $id : $query =========="
    if time "$QMD" search "$query" -c "$collection" --json -n 3 >"$LAB/results/$id.json" 2>"$LAB/results/$id.stderr"; then
        echo "PROBE RC: 0"
    else
        echo "PROBE ERROR: $?"
    fi
    cat "$LAB/results/$id.stderr"
    wc -c "$LAB/results/$id.json"
    head -c 10000 "$LAB/results/$id.json"
    echo
}
probe Q01 oracle19 'ORA-01552'
probe Q02 oracle19 'V$ROLLSTAT'
probe Q03 postgresql18 'MVCC'
probe Q04 postgresql18 'concurrent readers writers row versions'
probe Q05 postgresql18 'VACUUM FULL'
probe Q06 oracle19 'ORA-99999'
echo "===== K06 PROBES FINISHED (review results) ====="
