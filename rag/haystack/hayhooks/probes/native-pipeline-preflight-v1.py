#!/usr/bin/env python3
"""Read-only native Haystack capability and pipeline preflight; no deployment or LLM generation."""
import importlib.metadata as md
import inspect
import json
import re
import time

from haystack import Pipeline
from haystack.dataclasses import ChatMessage
from haystack.components.builders import ChatPromptBuilder
from haystack.components.joiners import DocumentJoiner
from haystack.components.retrievers import SentenceWindowRetriever
from haystack.components.generators.chat import OpenAIChatGenerator
from haystack_integrations.document_stores.opensearch import OpenSearchDocumentStore
from haystack_integrations.components.retrievers import opensearch as retrievers
from haystack_integrations.components.embedders.huggingface_api import HuggingFaceAPITextEmbedder
from hayhooks import streaming_generator

INDEX = "skynet-hs-multi-cosine-v1"

def emit(label, value):
    print(label, json.dumps(value, ensure_ascii=False, default=str), flush=True)

for package in ("haystack-ai", "opensearch-haystack", "hayhooks", "huggingface-api-haystack"):
    emit("VERSION", {package: md.version(package)})

for name in ("OpenSearchHybridRetriever", "OpenSearchMetadataRetriever", "OpenSearchBM25Retriever", "OpenSearchEmbeddingRetriever"):
    cls = getattr(retrievers, name, None)
    emit("CAPABILITY", {"name": name, "available": cls is not None, "init": str(inspect.signature(cls)) if cls else None, "run": str(inspect.signature(cls.run)) if cls else None})
for cls in (Pipeline, DocumentJoiner, SentenceWindowRetriever, ChatPromptBuilder, OpenAIChatGenerator):
    emit("CAPABILITY", {"name": cls.__name__, "init": str(inspect.signature(cls)), "run": str(inspect.signature(cls.run))})
emit("STREAMING", str(inspect.signature(streaming_generator)))

store = OpenSearchDocumentStore(hosts="http://127.0.0.1:9200", index=INDEX, embedding_dim=1024, use_ssl=False, verify_certs=False, create_index=False)
before = store.count_documents()
emit("INDEX", {"name": INDEX, "count": before})
for method in ("get_metadata_fields_info", "get_metadata_field_unique_values"):
    fn = getattr(store, method, None)
    emit("METADATA_API", {"name": method, "signature": str(inspect.signature(fn)) if fn else None})
if hasattr(store, "get_metadata_field_unique_values"):
    for field in ("product", "version", "document_type"):
        try:
            emit("METADATA_VALUES", {"field": field, "result": store.get_metadata_field_unique_values(field, size=100)})
        except Exception as exc:
            emit("METADATA_ERROR", {"field": field, "type": type(exc).__name__, "message": str(exc)})

hybrid_cls = getattr(retrievers, "OpenSearchHybridRetriever", None)
if hybrid_cls is None:
    raise SystemExit("Native hybrid class unavailable; inspect installed two-retriever graph instead. No changes made.")

embedder = HuggingFaceAPITextEmbedder(api_type="text_embeddings_inference", api_params={"url": "http://192.168.0.171:6381"}, token=None, truncate=False)
pipe = Pipeline()
pipe.add_component("hybrid", hybrid_cls(document_store=store, embedder=embedder, top_k_bm25=10, top_k_embedding=10, join_mode="reciprocal_rank_fusion", top_k=6, embedding_retriever={"efficient_filtering": True}))
pipe.add_component("window", SentenceWindowRetriever(document_store=store, window_size=1))
pipe.add_component("prompt", ChatPromptBuilder(template=[ChatMessage.from_user(
    """{% for doc in documents %}
[D{{ loop.index }}] {{ doc.meta.get('file_name') }} | anchor page {{ doc.meta.get('page_number') }}
{{ windows[loop.index0] }}
{% endfor %}
Question: {{ question }}"""
)], required_variables=["documents", "windows", "question"]))
pipe.connect("hybrid.documents", "window.retrieved_documents")
pipe.connect("hybrid.documents", "prompt.documents")
pipe.connect("window.context_windows", "prompt.windows")

oracle = {"operator":"AND","conditions":[{"field":"meta.product","operator":"==","value":"oracle-db"},{"field":"meta.version","operator":"==","value":"19c"}]}
cases = [
    ("GENERAL", "¿Qué es ZFS y cómo funciona?", None),
    ("EXACT", "Oracle 19c ORA-01552: causa y acción oficial", oracle),
    ("COMPARISON", "Diferencias entre ZFS de Solaris y LVM de Linux", None),
]
for case, query, filters in cases:
    t = time.perf_counter()
    result = pipe.run({"hybrid":{"query":query,"filters_bm25":filters,"filters_embedding":filters},"prompt":{"question":query}}, include_outputs_from={"hybrid","window"})
    docs = result["hybrid"]["documents"]
    windows = result["window"]["context_windows"]
    if len(docs) != len(windows):
        raise RuntimeError("Unexpected window mapping; do not assume source alignment")
    prompt = result["prompt"]["prompt"][0].text
    emit("CASE", {"id":case,"ms":round((time.perf_counter()-t)*1000,2),"query":query,"filter":filters,"docs":len(docs),"context_words":sum(len(w.split()) for w in windows),"prompt_chars":len(prompt)})
    for d, w in zip(docs, windows):
        m = d.meta
        emit("SOURCE", {"id":d.id,"score":d.score,"product":m.get("product"),"version":m.get("version"),"file":m.get("file_name"),"page":m.get("page_number"),"source_id":m.get("source_id"),"split_id":m.get("split_id"),"split_idx_start":m.get("split_idx_start"),"words":len(w.split()),"ora_anchor":bool(re.search(r"(?<![\w-])ORA-01552(?![\w-])",w,re.I)),"sample":w[:450]})
    if case == "EXACT":
        emit("EXACT_CHECK", {"literal_in_prompt":bool(re.search(r"(?<![\w-])ORA-01552(?![\w-])", "\n".join(windows),re.I)), "scope_ok":all(d.meta.get("product")=="oracle-db" and d.meta.get("version")=="19c" for d in docs)})
    if case == "COMPARISON":
        emit("COMPARISON_SCOPE", sorted(set((str(d.meta.get("product")),str(d.meta.get("version"))) for d in docs)))

after = store.count_documents()
emit("FINAL", {"count_before":before,"count_after":after,"unchanged_count":before==after,"llm_called":False,"deployed":False})
print("PREFLIGHT COMPLETE — retrieval and wiring only; not answer-quality acceptance.", flush=True)
