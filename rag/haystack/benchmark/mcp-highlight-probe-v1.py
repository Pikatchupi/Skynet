#!/usr/bin/env python3
"""Read-only native OpenSearch highlighting on frozen protected candidates."""
import json
import runpy
import sys
import time
import urllib.request
import urllib.error
from pathlib import Path

root = Path(sys.argv[1])
m = runpy.run_path("/opt/haystack/pipelines-mcp/search_knowledge/pipeline_wrapper.py")
url = "http://127.0.0.1:9200/" + m["INDEX"] + "/_search"
for case, anchor in (("R01", "ORA-01552"), ("R02", "V$ROLLSTAT")):
    saved = json.loads((root / (case + ".json")).read_text())
    ids = saved["protected"]
    assert ids, case
    print("\n====", case, anchor, "====", flush=True)
    for field, query in (
        ("content.technical", {"term": {"content.technical": anchor.lower()}}),
        ("content", {"match_phrase": {"content": {"query": anchor}}})
    ):
        body = {
            "size": len(ids),
            "query": {"ids": {"values": ids}},
            "_source": {"excludes": ["embedding"]},
            "highlight": {
                "type": "unified",
                "order": "score",
                "fragment_size": 1000,
                "number_of_fragments": 2,
                "pre_tags": [""],
                "post_tags": [""],
                "fields": {field: {"highlight_query": query}}
            }
        }
        req = urllib.request.Request(url, data=json.dumps(body).encode(),
            headers={"Content-Type": "application/json"})
        t = time.monotonic()
        try:
            with urllib.request.urlopen(req, timeout=30) as response:
                result = json.load(response)
        except urllib.error.HTTPError as e:
            print(field, "HTTP", e.code, e.read().decode()[:2000])
            continue
        print(field, "server_ms", result.get("took"), "wall_ms", round((time.monotonic()-t)*1000,2))
        for hit in result["hits"]["hits"]:
            source = hit.get("_source", {})
            meta = source.get("meta", {})
            fragments = hit.get("highlight", {}).get(field, [])
            print("ID",hit["_id"],"file",meta.get("file_name",source.get("file_name")),
                "page",meta.get("page_number",source.get("page_number")),
                "original_chars",len(source.get("content","")),
                "highlight_chars",sum(map(len,fragments)))
            for fragment in fragments:
                print(fragment)
                print("---")
print("PROBE COMPLETE — NO INDEX OR SERVICE CHANGES")
