#!/usr/bin/env python3
"""A07-F2: real local evidence + existing W1; offline web replay.
Manual policy/query plan. No LLM, external web requests or index writes.
"""
import hashlib
import json
import runpy
import time
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from haystack_integrations.document_stores.opensearch import OpenSearchDocumentStore
from haystack_integrations.components.retrievers.opensearch import OpenSearchBM25Retriever, OpenSearchEmbeddingRetriever
from haystack_integrations.components.embedders.huggingface_api import HuggingFaceAPITextEmbedder
from haystack.components.retrievers import SentenceWindowRetriever

ROOT = Path("/opt/haystack/benchmark/results/gemma-searxng-live-v1-20261206-190707-016350")
gate = runpy.run_path(str(Path(__file__).with_name("research-gate-v1.py")))["gate"]
index = "skynet-hs-multi-cosine-v1"
store = OpenSearchDocumentStore(hosts="http://127.0.0.1:9200", index=index,
    embedding_dim=1024, use_ssl=False, verify_certs=False)
assert store.count_documents() == 51810
bm = OpenSearchBM25Retriever(document_store=store, top_k=10)
vec = OpenSearchEmbeddingRetriever(document_store=store, top_k=10, efficient_filtering=True)
emb = HuggingFaceAPITextEmbedder(api_type="text_embeddings_inference",
    api_params={"url": "http://192.168.0.171:6381"}, token=None, truncate=False)
win = SentenceWindowRetriever(document_store=store, window_size=1)
# Use Haystack's metadata filters instead of assuming OpenSearch keyword mapping.
filt = {"operator":"AND","conditions":[
    {"field":"meta.version","operator":"==","value":"18.7"}]}
queries = ["PostgreSQL 18 release notes asynchronous I/O GIN indexes parallel builds",
           "PostgreSQL 18.7 release notes changes security fixes"]
policy = {"allowed_tools":["search_knowledge","search_web","read_webpage"],
          "required_evidence":["local_document","webpage"],
          "as_of":"2026-12-06","max_publication_age_days":90}
events = []
evidence = []
contexts = []
seen = set()
t = time.perf_counter()
for q in queries:
    print("QUERY:", q, flush=True)
    lexical = bm.run(query=q, filters=filt)["documents"]
    vector = vec.run(query_embedding=emb.run(text=q)["embedding"], filters=filt)["documents"]
    ids = []
    for d in lexical[:2] + vector[:2]:
        if d.id in seen:
            continue
        seen.add(d.id)
        assert d.meta.get("version") == "18.7"
        # Confirm actual document identity, not merely a matching version number.
        name = str(d.meta.get("file_name", ""))
        if "postgresql" not in name.lower():
            continue
        for txt in win.run(retrieved_documents=[d], window_size=1)["context_windows"]:
            if not txt.strip():
                continue
            label = "D" + str(len(contexts)+1)
            ids.append(label)
            contexts.append({"id":label,"document_id":d.id,"meta":d.meta,"text":txt,
                             "sha256":hashlib.sha256(txt.encode()).hexdigest()})
            evidence.append({"id":label,"kind":"local_document","simulated":False,
                             "integrity_ok":True,"content_present":True})
    events.append({"tool":"search_knowledge","status":"success","query":q,"evidence_ids":ids})
elapsed = (time.perf_counter()-t)*1000
# W1 is an archived real page, not a new network call.
meta = json.loads((ROOT/"W1-metadata.json").read_text())
html = (ROOT/"W1-original.html").read_bytes()
page = (ROOT/"W1-extracted.md").read_text()
req = json.loads((ROOT/"A07-clean-context-request.json").read_text())
record = next(json.loads(m["content"]) for m in req["messages"] if m["role"]=="tool" and json.loads(m["content"]).get("source")=="webpage")
assert hashlib.sha256(html).hexdigest()==meta["sha256"]
assert record["content"]==page and record["url"]==meta["url"]
assert meta["url"]=="https://www.postgresql.org/about/news/postgresql-18-released-3142/"
assert 'date: "2025-09-25"' in page
evidence.append({"id":"W1","kind":"webpage","simulated":False,"integrity_ok":True,
                 "content_present":True,"official_domain":True,"publication_date":"2025-09-25"})
events.append({"tool":"read_webpage","status":"success","evidence_ids":["W1"],"replayed":True})
result = gate(policy,events,evidence,[])
out = ROOT / ("A07-F2-local-"+datetime.now(ZoneInfo("Europe/Madrid")).strftime("%Y%m%d-%H%M%S-%f"))
out.mkdir()
report = {"policy":policy,"events":events,"evidence":evidence,"contexts":contexts,
          "decision":result,"retrieval_ms":elapsed,
          "limitations":["manual queries and version filter","local integrity flag denotes successful retrieval, not PDF byte verification","W1 archived replay","semantic relevance pending manual review"]}
(out/"report.json").write_text(json.dumps(report,indent=2,ensure_ascii=False))
print("RETRIEVAL_MS:", round(elapsed,2))
for c in contexts:
    print("\n",c["id"],c["meta"].get("file_name"),"ANCHOR_PAGE",c["meta"].get("page_number"))
    print(c["text"][:1500])
print("\nGATE:",json.dumps(result,indent=2))
print("RESULTS:",out)
assert contexts, "No local evidence retrieved; inspect metadata and query plan"
assert result["decision"]=="BLOCK"
assert result["findings"]==["NO_RECENT_OFFICIAL_WEB_EVIDENCE"],result
print("F2: structural PASS; semantic relevance pending")
