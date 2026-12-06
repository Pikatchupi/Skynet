#!/usr/bin/env python3
"""Read-only inventory of possible wrapped technical identifiers; no automatic repairs."""
import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from opensearchpy import OpenSearch, helpers

# Conservative first pass: uppercase underscore identifier, newline,
# uppercase continuation on its own line, then a recognizable SQL datatype.
# Candidates are not automatically proven corrections.
PATTERN = re.compile(
    r"(?m)^[ \t]*([A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+_?)[ \t]*\r?\n"
    r"[ \t]*([A-Z][A-Z0-9_]*)[ \t]*\r?\n"
    r"[ \t]*(NUMBER|VARCHAR2|VARCHAR|CHAR|NCHAR|NVARCHAR2|RAW|DATE|TIMESTAMP|CLOB|BLOB|INTEGER|FLOAT|DECIMAL)\b"
)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("/opt/haystack/benchmark/identifier-audit-v1.json"))
    args = parser.parse_args()
    client = OpenSearch(hosts=["http://127.0.0.1:9200"])
    index = "skynet-hs-multi-v1"
    before = client.count(index=index)["count"]
    assert before == 51810, before
    matches = []
    scanned = 0
    for hit in helpers.scan(client, index=index, query={
        "query":{"match_all":{}},
        "_source":["content","file_name","page_number","split_id","product","version"]
    }, size=500):
        scanned += 1
        src = hit["_source"]
        s = src.get("content","")
        for m in PATTERN.finditer(s):
            matches.append({
                "id":hit["_id"], "file":src.get("file_name"),
                "page":src.get("page_number"), "split":src.get("split_id"),
                "product":src.get("product"), "version":src.get("version"),
                "left":m[1], "right":m[2], "candidate":m[1]+m[2],
                "datatype":m[3], "excerpt":s[max(0,m.start()-80):m.end()+180]
            })
    assert scanned == before == client.count(index=index)["count"]
    counts = Counter(m["file"] for m in matches)
    unique = defaultdict(set)
    for m in matches: unique[m["file"]].add(m["candidate"])
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps({"index":index,"scanned":scanned,"matches":matches},indent=2,ensure_ascii=False)+"\n")
    print("===== IDENTIFIER AUDIT V1 =====")
    print("Chunks scanned:",scanned)
    print("Candidate occurrences:",len(matches))
    print("Distinct candidate strings:",len({m["candidate"] for m in matches}))
    print("Affected candidate files:",len(counts))
    for file,n in counts.most_common():
        print(f"{file} | occurrences={n} | distinct={len(unique[file])}")
    for m in matches[:60]:
        print(f'{m["file"]} | chunk_page={m["page"]} | {m["left"]} + {m["right"]} -> {m["candidate"]}')
    print("Known V087 pattern:",sum(m["candidate"]=="ESTD_PGA_CACHE_HIT_PERCENTAGE" for m in matches))
    print("Full report:",args.output)
    print("AUDIT COMPLETED — candidates only; no index writes")
if __name__=="__main__": main()
