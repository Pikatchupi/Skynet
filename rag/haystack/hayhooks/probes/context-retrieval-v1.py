#!/usr/bin/env python3
"""Read-only retrieval comparison, no LLM calls or changes to deployed service."""
import argparse
import json
import re
import runpy
import time
from pathlib import Path

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("export", type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    core = runpy.run_path(str(root / "skynet-tecnico" / "pipeline_wrapper.py"))
    chats = json.loads(args.export.read_text())
    chat = chats[0]["chat"]
    messages = chat["history"]["messages"]
    last = messages[chat["history"]["currentId"]]
    if last["role"] == "assistant":
        last = messages[last["parentId"]]
    assert last["role"] == "user"
    prev = messages[last["parentId"]]
    assert prev["role"] == "assistant"
    first = messages[prev["parentId"]]
    assert first["role"] == "user"
    history = [first, prev, last]
    chosen = core["scope"](history)
    assert chosen
    q = last["content"]
    # Previous answer is search context only, not verified evidence.
    prior = re.sub(r"\[D\d+\]", "", prev["content"])
    prior = re.sub(r"[*`]", "", prior)
    candidates = {
        "A-current-only": q,
        "B-observed-rewrite": q + "\nOracle 19c ORA-01552 diagnostic read-only SQL queries",
        "C-prior-question": q + "\n" + first["content"],
        "D-prior-question-and-answer": q + "\n" + first["content"] + "\n" + prior[:1800],
    }
    # Diagnostic markers are evaluation only, never appended to search strings.
    markers = ["ORA-01552", "V$PARAMETER", "V$ROLLSTAT", "V$ROLLNAME",
               "DBA_ROLLBACK_SEGS", "UNDO_MANAGEMENT", "UNDO_TABLESPACE",
               "ROLLBACK_SEGMENTS"]
    output = {}
    for name, search in candidates.items():
        t = time.perf_counter()
        contexts, anchors, protected, missing = core["retrieve"](search, chosen)
        elapsed = (time.perf_counter() - t) * 1000
        print("\n===", name, "===", flush=True)
        print("MS:", round(elapsed, 2), "ANCHORS:", anchors, "MISSING:", missing)
        print("SEARCH:", search)
        for c in contexts:
            hits = [m for m in markers if re.search(r"(?<![\w$])"+re.escape(m)+r"(?![\w$])", c["text"], re.I)]
            print(c["label"], c["meta"].get("file_name"), "PAGE:", c["meta"].get("page_number"), "MARKERS:", hits)
        output[name] = dict(search=search, retrieval_ms=elapsed, anchors=anchors, protected=protected, missing=missing, contexts=contexts)
    dest = Path("/opt/haystack/benchmark/results") / ("hayhooks-context-retrieval-"+time.strftime("%Y%m%d-%H%M%S")+".json")
    dest.parent.mkdir(parents=True, exist_ok=True)
    import os
    os.umask(0o077)
    dest.write_text(json.dumps(output, ensure_ascii=False, indent=2))
    print("\nLOCAL EVIDENCE:", dest)

if __name__ == "__main__":
    main()
