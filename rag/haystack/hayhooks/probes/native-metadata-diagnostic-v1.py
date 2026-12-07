#!/usr/bin/env python3
"""Read-only diagnostic of existing metadata and query-time lexical boosting.
No model inference, reindexing, deployment or new dependencies. Full evidence stays local.
"""
import copy
import datetime
import inspect
import json
import re
import time
from pathlib import Path

from opensearchpy import OpenSearch
from haystack.components.joiners import DocumentJoiner
from haystack.components.retrievers import SentenceWindowRetriever
from haystack_integrations.document_stores.opensearch import OpenSearchDocumentStore
from haystack_integrations.components.retrievers.opensearch import (
    OpenSearchBM25Retriever, OpenSearchEmbeddingRetriever, OpenSearchMetadataRetriever,
)
from haystack_integrations.components.embedders.huggingface_api import HuggingFaceAPITextEmbedder

INDEX = "skynet-hs-multi-cosine-v1"
ROOT = Path("/opt/haystack/benchmark/results")
TEI = "http://192.168.0.171:6381"
ORACLE = {"operator":"AND","conditions":[{"field":"meta.product","operator":"==","value":"oracle-db"},{"field":"meta.version","operator":"==","value":"19c"}]}

def emit(label, data):
    print(label, json.dumps(data, ensure_ascii=False, default=str), flush=True)

def fields_of(properties, prefix=""):
    result = {}
    for key, spec in properties.items():
        name = prefix + key
        result[name] = spec.get("type", "object")
        result.update(fields_of(spec.get("properties", {}), name+"."))
        result.update(fields_of(spec.get("fields", {}), name+"."))
    return result

def row(doc):
    return {"id":doc.id,"score":doc.score,"meta":doc.meta,"content":doc.content or ""}

def preview(doc, token):
    # A display aid only, not a relevance metric.
    text = doc.content or ""
    pos = text.casefold().find(token.casefold())
    start = max(0, pos-90) if pos >= 0 else 0
    return text[start:start+320].replace("\n", " ")

def main():
    client = OpenSearch(hosts=["http://127.0.0.1:9200"], timeout=30)
    store = OpenSearchDocumentStore(hosts="http://127.0.0.1:9200", index=INDEX,
        embedding_dim=1024, use_ssl=False, verify_certs=False, create_index=False)
    before = store.count_documents()
    mapping = client.indices.get_mapping(index=INDEX)[INDEX]["mappings"]
    fields = fields_of(mapping["properties"])
    metadata = store.get_metadata_fields_info()
    report = {"index":INDEX,"count_before":before,"mapping":mapping,"metadata":metadata,"cases":[]}
    emit("MAPPING", {k:v for k,v in fields.items() if not k.startswith("embedding")})
    emit("METADATA_FIELDS", metadata)
    # Haystack versions differ in storage layout; use the actual text mappings.
    title_fields = [k for k,v in fields.items() if v=="text" and k.split(".")[-1] in ("title", "file_name", "document_type")]
    for base in ("title","file_name","document_type","meta.title","meta.file_name","meta.document_type"):
        for suffix in (".text",".analyzed"):
            if fields.get(base+suffix)=="text" and base+suffix not in title_fields:
                title_fields.append(base+suffix)
    emit("BOOSTABLE_TEXT_FIELDS", title_fields)
    report["boostable_fields"]=title_fields
    # Metadata discovery returns values, not evidence Documents.
    names = [name for name in ("title","file_name","document_type","product") if name in metadata or "meta."+name in metadata]
    if names:
        try:
            lookup = OpenSearchMetadataRetriever(document_store=store, metadata_fields=names, top_k=5, mode="fuzzy")
            result = lookup.run(query="ZFS")
            report["metadata_lookup"]=result
            emit("METADATA_LOOKUP", result)
        except Exception as exc:
            emit("METADATA_LOOKUP_ERROR", str(exc))
            report["metadata_lookup_error"]=str(exc)
    else:
        emit("METADATA_LOOKUP_SKIPPED", "No expected field names returned by metadata API")

    bm=OpenSearchBM25Retriever(document_store=store, top_k=10)
    vec=OpenSearchEmbeddingRetriever(document_store=store, top_k=10, efficient_filtering=True)
    emb=HuggingFaceAPITextEmbedder(api_type="text_embeddings_inference",api_params={"url":TEI},token=None,truncate=False)
    joiner=DocumentJoiner(join_mode="reciprocal_rank_fusion",top_k=6)
    window=SentenceWindowRetriever(document_store=store,window_size=1)
    # Preserve exact installed implementation for diagnosis, not an assumed upstream version.
    fn=getattr(store,"_bm25_retrieval",None)
    if fn:
        try: report["installed_bm25_source"]=inspect.getsource(fn)
        except (OSError,TypeError): pass
    cases=[
        ("ZFS","¿Qué es ZFS y cómo funciona?",None,"ZFS"),
        ("ORA","Oracle 19c ORA-01552: causa y acción oficial",ORACLE,"ORA-01552"),
        ("VIEW","Oracle 19c V$ROLLSTAT: descripción y columnas",ORACLE,"V$ROLLSTAT"),
    ]
    for name,q,filt,token in cases:
        t=time.perf_counter()
        analyzed=client.indices.analyze(index=INDEX,body={"field":"content","text":q})
        tokens=[x["token"] for x in analyzed["tokens"]]
        emit("TOKENS", {"case":name,"tokens":tokens})
        b=bm.run(query=q,filters=filt)["documents"]
        v=vec.run(query_embedding=emb.run(text=q)["embedding"],filters=filt)["documents"]
        base=joiner.run(documents=[copy.deepcopy(b),copy.deepcopy(v)])["documents"]
        case={"id":name,"query":q,"filters":filt,"tokens":tokens,"bm25":[row(d) for d in b],"vector":[row(d) for d in v],"variants":{}}
        variants=[("BASE",base)]
        if title_fields:
            # The content match remains mandatory. Title matches only boost.
            # Factor 2 is a single diagnostic setting, not an optimized parameter.
            clause={"must":[{"match":{"content":{"query":"$query","operator":"or"}}}],
                    "should":[{"multi_match":{"query":"$query","type":"most_fields","fields":[f+"^2" for f in title_fields]}}]}
            if filt is not None: clause["filter"]="$filters"
            custom={"query":{"bool":clause}}
            try:
                boosted=bm.run(query=q,filters=filt,custom_query=custom)["documents"]
                if filt is not None and any(d.meta.get("product")!="oracle-db" or d.meta.get("version")!="19c" for d in boosted):
                    raise RuntimeError("Custom query failed scope control")
                case["bm25_boosted"]=[row(d) for d in boosted]
                case["custom_query"]=custom
                variants.append(("TITLE_BOOST",joiner.run(documents=[copy.deepcopy(boosted),copy.deepcopy(v)])["documents"]))
            except Exception as exc:
                case["boost_error"]=str(exc)
                emit("BOOST_ERROR",{"case":name,"error":str(exc)})
        for label,docs in (("BM25",b),("VECTOR",v)):
            for rank,d in enumerate(docs,1):
                emit("CANDIDATE",{"case":name,"branch":label,"rank":rank,"id":d.id,"score":d.score,
                    "file":d.meta.get("file_name"),"page":d.meta.get("page_number"),"sample":preview(d,token)})
        if "bm25_boosted" in case:
            for rank,d in enumerate(boosted,1):
                emit("CANDIDATE",{"case":name,"branch":"BM25_BOOST","rank":rank,"id":d.id,"score":d.score,
                    "file":d.meta.get("file_name"),"page":d.meta.get("page_number"),"sample":preview(d,token)})
        for label,docs in variants:
            selected=[]
            for rank,d in enumerate(docs,1):
                windows=window.run(retrieved_documents=[d])["context_windows"]
                if len(windows)!=1: raise RuntimeError("Unexpected window output")
                text=windows[0]
                selected.append({**row(d),"window":text})
                emit("SELECTED",{"case":name,"variant":label,"rank":rank,"id":d.id,"score":d.score,
                    "file":d.meta.get("file_name"),"page":d.meta.get("page_number"),
                    "anchor_in_raw":token.casefold() in (d.content or "").casefold(),
                    "anchor_in_window":token.casefold() in text.casefold(),
                    "words":len(text.split()),"sample":preview(d,token)})
            case["variants"][label]=selected
        case["ms"]=round((time.perf_counter()-t)*1000,2)
        report["cases"].append(case)
        emit("CASE_DONE",{"id":name,"ms":case["ms"],"variants":list(case["variants"])})
    report["count_after"]=store.count_documents()
    if report["count_after"]!=before: raise RuntimeError("Index count changed during diagnostic")
    ROOT.mkdir(parents=True,exist_ok=True)
    stamp=datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d-%H%M%S-%f")
    output=ROOT/f"native-metadata-diagnostic-v1-{stamp}.json"
    output.write_text(json.dumps(report,ensure_ascii=False,indent=2,default=str)+"\n")
    output.chmod(0o600)
    emit("FINAL",{"count_before":before,"count_after":report["count_after"],"llm_called":False,"deployed":False,"evidence":str(output)})
    print("DIAGNOSTIC COMPLETE — full evidence saved; semantic relevance not yet judged.",flush=True)

if __name__=="__main__":
    main()
