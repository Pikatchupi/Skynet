#!/usr/bin/env python3
"""Directed AR25-E: expand only the archived PostgreSQL activity anchor.
Use the existing Haystack SentenceWindowRetriever and existing index.
No reindexing, no service config changes, no database SQL execution.
"""
import json
import runpy
import subprocess
import sys
import tempfile
from pathlib import Path
from haystack.components.retrievers import SentenceWindowRetriever
from haystack_integrations.document_stores.opensearch import OpenSearchDocumentStore

ROOT=Path(__file__).resolve().parent
B=runpy.run_path(str(ROOT/"ar25-batch.py"))
archive=json.loads(Path("/tmp/skynet-ar25-8r0w6ipv/retrieval.json").read_text())
out=Path(tempfile.mkdtemp(prefix="skynet-ar25-neighbors-"))
print("RESULTS:",out,flush=True)
response=archive["raw"]["P01"]
assert not response["error"]
env=json.loads(response["result"]) if isinstance(response["result"],str) else response["result"]
assert not env.get("isError")
e=json.loads(env["content"][0]["text"])
assert e["status"]=="retrieved" and not e["missing_exact"]
source=next(s for s in e["sources"] if s["label"]=="D1")
assert source["product"]=="postgresql" and source["version"]=="18.7"
store=OpenSearchDocumentStore(hosts="http://127.0.0.1:9200",index="skynet-hs-multi-metaembed-v1",embedding_dim=1024,use_ssl=False,verify_certs=False)
assert store.count_documents()==51810
docs=store.filter_documents(filters={"field":"id","operator":"==","value":source["id"]})
assert len(docs)==1 and docs[0].id==source["id"], "Original anchor not uniquely resolved"
anchor=docs[0]
scope={"file_name":source["file"],"product":source["product"],"version":source["version"]}
assert all(anchor.meta.get(k)==v for k,v in scope.items())
retriever=SentenceWindowRetriever(document_store=store,window_size=1)
required={"pid","state","query"} # directed test oracle, never sent to Gemma
for radius in (2,3,4):
    result=retriever.run(retrieved_documents=[anchor],window_size=radius)
    context=result["context_documents"]
    assert context and all(all(d.meta.get(k)==v for k,v in scope.items()) for d in context)
    assert len(result["context_windows"])==1
    body=result["context_windows"][0]
    pages=sorted({d.meta["page_number"] for d in context if type(d.meta.get("page_number")) is int})
    assert pages and all(p>0 for p in pages)
    extracted=B["extract"]("pg_stat_activity","postgres",[("D1",body)])
    cols=extracted[2] if extracted else {}
    print("RADIUS",radius,"PAGES",pages,"MISSING",sorted(required-set(cols)),flush=True)
    (out/f"radius-{radius}.json").write_text(json.dumps({"pages":pages,"columns":cols,"text":body,"documents":[{"id":d.id,"meta":d.meta} for d in context]},ensure_ascii=False,indent=2))
    if required<=set(cols):
        # Replace just the original window; preserve scope and real physical-page metadata.
        blocks=B["M"]["CONTROLS"]["SOURCE_BOUNDARY"].split(e["documentation"])
        header=next(b.splitlines()[0] for b in blocks if b.startswith("[D1] Archivo:"))
        replacement=header+"\nPáginas físicas registradas de los fragmentos: "+", ".join(map(str,pages))+"\n"+body+"\n\n"
        e["documentation"]="".join(replacement if b.startswith("[D1] Archivo:") else b for b in blocks)
        source["pages"]=pages
        env["content"][0]["text"]=json.dumps(e,ensure_ascii=False)
        response["result"]=json.dumps(env,ensure_ascii=False)
        break
else:
    print("No complete P01 schema within bounded expansion; no forced generation.",flush=True)
archive_path=out/"retrieval.json"
archive_path.write_text(json.dumps(archive,ensure_ascii=False,indent=2))
subprocess.run([sys.executable,"-u",str(ROOT/"ar25-batch.py"),"--targeted","--reuse",str(archive_path),"--case","P01","--case","P02"],check=True)
