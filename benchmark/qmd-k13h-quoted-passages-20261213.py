#!/usr/bin/env python3
"""K13-H: isolated QMD 2.9.0 PR1147-derived passage scorer regression.

Run inside CT251. No changes to the installed package, config or corpus.
The temporary package uses the existing K09 index; normal query caches may change.
"""
import asyncio
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

LAB = Path("/opt/skynet-qmd-lab-v1")
PKG = LAB / "app/node_modules/@tobilu/qmd"
NODE = LAB / "runtime/node-v24.24.0-linux-x64/bin/node"
PILOT = LAB / "k09-four-manuals"
DOCS = LAB / "pages-v1/ora19-pages"
ORIGINAL = PKG / "dist/store.js"
EXPECTED_SHA = "fe52319fad22f35114facd1808253908dfcc69faf8343bc33e3ab7449aa2b824"

os.environ.update(
    PATH=str(NODE.parent) + ":/root/.local/bin:/usr/local/bin:/usr/bin:/bin",
    XDG_CONFIG_HOME=str(PILOT / "config"),
    XDG_CACHE_HOME=str(PILOT / "cache"),
    QMD_CONFIG_DIR=str(PILOT / "config/qmd"),
    QMD_FORCE_CPU="1",
    PYTHONDONTWRITEBYTECODE="1",
)

# Derived from J-Hellmich/qmd PR #1147 (head fd65e1a47a34c013e63ed4c1188e826facc6bfa4).
# Preserve existing unquoted scoring; prefer literal positive phrases to
# token-normalized phrases, which in turn outrank loose word/intent matches.
# Do not reward literal quote delimiters in source text.
HELPER = r'''
function normalizePassagePhrase(text) {
    return normalizeCjkForFTS(text).replace(/[^\p{L}\p{N}]+/gu, " ").trim();
}

function makePassageScorer(query, minWordLength, intent, intentWeight) {
    const lowerQuery = query.toLowerCase();
    const intentTerms = intent ? extractIntentTerms(intent) : [];
    const words = [];
    const phrases = [];
    const loose = [];
    if (!lowerQuery.includes('"')) {
        words.push(...lowerQuery.split(/\s+/).filter(w => w.length >= minWordLength));
    } else {
        for (const match of lowerQuery.matchAll(/(-?)"([^"]*)(?:"|$)|[^\s"]+/g)) {
            if (match[2] === undefined) {
                if (match[0].length >= minWordLength) words.push(match[0]);
                continue;
            }
            if (match[1]) continue;
            const literal = match[2].trim();
            if (!literal) continue;
            const normalized = normalizePassagePhrase(literal);
            const escaped = literal.replace(/[.*+?^\$\{\}()|[\]\\]/g, "\\$&");
            const exact = new RegExp("(^|[^\\p{L}\\p{N}_])" + escaped +
                "(?=$|[^\\p{L}\\p{N}_])", "u");
            phrases.push({exact, normalized});
            loose.push(...literal.split(/\s+/).filter(w => w.length >= minWordLength));
        }
    }
    const weight = words.length + loose.length + intentTerms.length * intentWeight + 1;
    return text => {
        const lower = text.toLowerCase();
        let base = 0;
        for (const word of words) if (lower.includes(word)) base += 1;
        for (const term of intentTerms) if (lower.includes(term)) base += intentWeight;
        if (phrases.length) {
            if (phrases.some(p => p.exact.test(lower))) return base + 2 * weight;
            const tokens = " " + normalizePassagePhrase(lower) + " ";
            if (phrases.some(p => p.normalized && tokens.includes(" " + p.normalized + " ")))
                return base + weight;
            for (const word of loose) if (lower.includes(word)) base += 1;
        }
        return base;
    };
}

'''

UNIT = r'''
import fs from "node:fs";
import path from "node:path";
import {pathToFileURL} from "node:url";
const a = await import(pathToFileURL(process.argv[2]).href);
const b = await import(pathToFileURL(process.argv[3]).href);
const docs = process.argv[4];
let total=0, oldPass=0, newPass=0;
function test(group,query,body,expected) {
    const x=a.extractSnippet(body,query);
    const y=b.extractSnippet(body,query);
    total++; oldPass+=Number(x.line===expected); newPass+=Number(y.line===expected);
    console.log(JSON.stringify({group,query,expected,original:x.line,candidate:y.line,
        status:y.line===expected?"PASS":"FAIL"}));
}
for(const term of ["ORA-01552","V$PARAMETER","DBA_ROLLBACK_SEGS","V$TRANSACTION",
    "V$ROLLSTAT","rdisp/wp_no_dia","19.28.0.0","PA0007-ZTERF","C++","--no-cache",
    "CVE-2026-12345"]) {
    const body=["Unrelated introductory text","Another unrelated line",
        term+" official definition","Additional documentation"].join("\n");
    test("synthetic",term,body,3);
    test("synthetic",'"'+term+'"',body,3);
}
for(const [query,body,expected] of [
    ['"C++"',"C programming language\nOther text\nC++ official definition",3],
    ['"--no-cache"',"There is no cache available\nOther text\n--no-cache option",3],
    ['"V$PARAMETER"','Introduction\nV$PARAMETER official definition\nOther text\nSee also "V$PARAMETER"',2],
    ['"silver gasket"',"Keep silver away from gasket\nOther text\nInstall the silver gasket",3],
    ['"V$PARAMETER"',"GV$PARAMETER definition\nV$PARAMETER2 definition\nV$PARAMETER definition",3],
    ['"silver gasket"',"Keep silver away from gasket\nInstall the silver-gasket",2],
    ['service "grid panel" "iron bus"',"The grid panel and iron bus are linked.\nService the grid panel next.",2],
    ['"install bronze gasket"',"Other text\nInstalled bronze gaskets during assembly.",2],
    ['"inspect yellow cover"',"Other text\nInspect yellow cóver before assembly.",2],
    ['"silver gasket" -"gold gasket"',"Gold gasket only\nInstall the silver gasket",2],
    ['"silver gasket"',"quicksilver gasket\nOther text\nsilver gasket",3],
]) test("ambiguity",query,body,expected);
const real=[
    ["ORA-01552","error-messages","p02177-02252",1145],
    ["V$PARAMETER","reference","p01995-02073",2583],
    ["DBA_ROLLBACK_SEGS","reference","p01261-01362",2223],
    ["V$TRANSACTION","reference","p02216-02289",2998],
    ["V$ROLLSTAT","reference","p02073-02147",2147],
];
const files=fs.readdirSync(docs);
for(const [term,manual,range,expected] of real) {
    const found=files.filter(f=>f.includes(manual)&&f.includes(range));
    if(found.length!==1) throw Error("Unexpected corpus: "+term);
    const body=fs.readFileSync(path.join(docs,found[0]),"utf8");
    test("oracle",term,body,expected);
    test("oracle",'"'+term+'"',body,expected);
}
console.log(JSON.stringify({total,original_pass:oldPass,candidate_pass:newPass}));
if(newPass!==total) process.exitCode=2;
'''

CASES = [
    ("ORA-01552", "#3cb5d2", 1145, "Official Oracle 19c error cause and action",
     "ORA-01552 cannot use SYSTEM rollback segment"),
    ("V$PARAMETER", "#445d63", 2583, "Oracle 19c Reference view definition and columns",
     "V$PARAMETER dynamic performance view NAME VALUE columns"),
    ("DBA_ROLLBACK_SEGS", "#f5ace5", 2223, "Oracle 19c Reference view definition and columns",
     "DBA_ROLLBACK_SEGS rollback segment status and tablespace columns"),
    ("V$TRANSACTION", "#3cc19e", 2998, "Oracle 19c Reference view definition and columns",
     "V$TRANSACTION dynamic performance view transaction columns"),
    ("V$ROLLSTAT", "#7dc70c", 2147, "Oracle 19c Reference view definition and columns",
     "V$ROLLSTAT rollback segment statistics USN STATUS RSSIZE"),
]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def replace_section(src, marker, start_text, end_text, replacement):
    a = src.index(marker)
    b = src.index(start_text, a)
    c = src.index(end_text, b)
    return src[:b] + replacement + src[c:]


def patch(src):
    marker = "export function extractSnippet("
    assert src.count(marker) == 1 and "function makePassageScorer(" not in src
    assert "function normalizeCjkForFTS" in src or "normalizeCjkForFTS" in src
    src = src.replace(marker, HELPER + marker, 1)
    src = replace_section(src, marker, "    const queryTerms =", "    let bestLine",
        "    const scorePassage = makePassageScorer(query, 1, intent, INTENT_WEIGHT_SNIPPET);\n")
    src = replace_section(src, marker, "        const lineLower =", "        if (score > bestScore)",
        '        const score = scorePassage(lines[i] ?? "");\n')
    for function, variable in [("hybridQuery", "query"), ("structuredSearch", "primaryQuery")]:
        marker = "export async function " + function + "("
        assert src.count(marker) == 1, marker
        start = src.index(marker)
        end = src.find("\nexport ", start + len(marker))
        if end < 0:
            end = len(src)
        chunk = src[start:end]
        q = "    const queryTerms = " + variable + ".toLowerCase().split(/\\s+/).filter(t => t.length > 2);"
        assert chunk.count(q) == 1, function + " declaration drift"
        pos = chunk.index(q)
        tail = chunk.index("    const docChunkMap", pos)
        assert "const intentTerms = intent ? extractIntentTerms(intent) : [];" in chunk[pos:tail]
        chunk = chunk[:pos] + "    const scorePassage = makePassageScorer(" + variable + ", 3, intent, INTENT_WEIGHT_CHUNK);\n" + chunk[tail:]
        rx = r"(?m)^([ \t]*)const chunkLower = chunks\[i\]\.text\.toLowerCase\(\);\n[\s\S]*?(?=^\1if \(score > bestScore\))"
        chunk, n = re.subn(rx, lambda m: m.group(1) + "const score = scorePassage(chunks[i].text);\n", chunk)
        assert n == 1, (function, n)
        src = src[:start] + chunk + src[end:]
    assert src.count("const scorePassage = makePassageScorer(") == 3
    return src


def run(args, timeout=90):
    return subprocess.run([str(x) for x in args], text=True, capture_output=True,
                          timeout=timeout, check=True)


def check(label, hits, case):
    term, docid, line, _, _ = case
    matches = [(i+1, h.get("line")) for i,h in enumerate(hits)
               if h.get("docid") == docid]
    ok = any(n == line for _, n in matches)
    print(json.dumps({"test":label, "term":term, "expected_doc":docid,
        "expected_line":line, "matches":matches, "status":"PASS" if ok else "FAIL"}), flush=True)
    return ok


async def mcp_probe(cli):
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    cfg = StdioServerParameters(command=str(NODE), args=[str(cli),"mcp"], env=dict(os.environ))
    checks = []
    async with stdio_client(cfg) as (r,w):
        async with ClientSession(r,w) as s:
            await s.initialize()
            for case in CASES:
                term, docid, line, intent, semantic = case
                for mode in ("lex", "hybrid-intent"):
                    searches = [{"type":"lex","query":'"'+term+'"'}]
                    args = {"searches": searches, "collections":["ora19-pages"],"rerank":False,"limit":5}
                    if mode == "hybrid-intent":
                        searches.append({"type":"vec","query":semantic})
                        args["intent"] = intent
                    result = await s.call_tool("query", args)
                    obj = result.model_dump(mode="json",by_alias=True)
                    assert not obj.get("isError",obj.get("is_error")), obj
                    structured = obj.get("structuredContent") or obj.get("structured_content")
                    assert isinstance(structured,dict), obj
                    ok = check("MCP "+mode, structured["results"], case)
                    checks.append(ok)
                    if ok:
                        got = await s.call_tool("get", {"file":docid,"fromLine":line,"maxLines":15,"lineNumbers":True})
                        data = got.model_dump(mode="json",by_alias=True)
                        getok = not data.get("isError",data.get("is_error")) and term.casefold() in json.dumps(data,ensure_ascii=False).casefold()
                        print(json.dumps({"test":"MCP get", "term":term, "status":"PASS" if getok else "FAIL"}),flush=True)
                        checks.append(getok)
    return checks


def main():
    before=sha(ORIGINAL)
    assert before == EXPECTED_SHA, ("Unexpected installed store.js",before)
    print("ORIGINAL SHA256",before,flush=True)
    with tempfile.TemporaryDirectory(prefix=".qmd-k13h-",dir=PKG.parent) as tmp:
        dst=Path(tmp)
        shutil.copytree(PKG,dst,dirs_exist_ok=True,symlinks=True)
        cand=dst/"dist/store.js"
        cand.write_text(patch(cand.read_text()))
        print("CANDIDATE SHA256",sha(cand),flush=True)
        run([NODE,"--check",cand])
        unit=dst/"k13h-unit.mjs"
        unit.write_text(UNIT)
        print("===== UNIT AND CORPUS REGRESSION =====",flush=True)
        ret=subprocess.run([str(NODE),str(unit),str(ORIGINAL),str(cand),str(DOCS)],timeout=120)
        if ret.returncode:
            raise SystemExit("Unit regression failed: no CLI/MCP run")
        cli=dst/"dist/cli/qmd.js"
        assert cli.exists(),cli
        print("===== CLI REGRESSION =====",flush=True)
        checks=[]
        for case in CASES:
            term,_,_,intent,semantic=case
            quote='"'+term+'"'
            lex="lex: "+quote
            opts=["-c","ora19-pages","-n","5","--format","json"]
            for mode,args in [
                ("BM25 unquoted",["search",term]),
                ("BM25 quoted",["search",quote]),
                ("structured lex",["query",lex,"--no-rerank"]),
                ("hybrid-intent",["query","intent: "+intent+"\n"+lex+"\nvec: "+semantic,"--no-rerank"]),
            ]:
                r=run([NODE,cli,*args,*opts])
                hits=json.loads(r.stdout)
                if isinstance(hits,dict):
                    hits=hits["results"]
                checks.append(check("CLI "+mode,hits,case))
        print("===== MCP REGRESSION =====",flush=True)
        checks.extend(asyncio.run(asyncio.wait_for(mcp_probe(cli),timeout=240)))
        print("INTEGRATION",sum(checks),"/",len(checks),flush=True)
        if not all(checks):
            raise SystemExit("Integration regression failed: not deployed")
    assert sha(ORIGINAL)==before
    print("K13-H PASS; candidate removed; installed store.js unchanged",flush=True)


if __name__ == "__main__":
    try:
        main()
    finally:
        print("FINAL ORIGINAL SHA256",sha(ORIGINAL),flush=True)
