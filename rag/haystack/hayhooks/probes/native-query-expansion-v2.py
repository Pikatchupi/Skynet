#!/usr/bin/env python3
"""Isolated native Haystack query expansion + multi-query retrieval probe.
Uses existing local Gemma and TEI; no final answer generation or service changes.
"""
import json
import re
import runpy
import time
import urllib.request
from pathlib import Path
from haystack.components.query import QueryExpander
from haystack.components.retrievers import MultiQueryTextRetriever, MultiQueryEmbeddingRetriever
from haystack.components.joiners import DocumentJoiner
from haystack.components.generators.chat import OpenAIChatGenerator
from haystack.utils import Secret

core = runpy.run_path(str(Path(__file__).resolve().parents[1] / "skynet-tecnico" / "pipeline_wrapper.py"))
q = "Oracle 19c ORA-01552: ¿Qué consultas SQL de solo lectura puedo utilizar para diagnosticarlo? Contexto: system rollback segment, non-system tablespace, rollback_segments, undo tablespace."
filt = {"operator":"AND","conditions":[{"field":"meta.product","operator":"==","value":"oracle-db"},{"field":"meta.version","operator":"==","value":"19c"}]}
with urllib.request.urlopen(core["LLM"]+"/v1/models", timeout=10) as r:
    model = json.load(r)["data"][0]["id"]
assert "gemma-4-26b" in model.lower()
generator = OpenAIChatGenerator(api_key=Secret.from_token("skynet-local"), model=model,
    api_base_url=core["LLM"]+"/v1", timeout=600, max_retries=0,
    generation_kwargs={"max_tokens":2048,"seed":42,"response_format":{"type":"json_object"}})
expander = QueryExpander(chat_generator=generator, n_expansions=4, include_original_query=True,
    prompt_template="""Generate {{ n_expansions }} complementary short English technical search queries for: {{ query }}
The original query and its exact technical error identifiers are searched separately. Do not repeat error codes in any expansion. Generate distinct searches targeting complementary underlying mechanisms, configuration parameters, diagnostic views, and read-only troubleshooting procedures relevant to the question. Use concise English documentation terminology and preserve the product and version. Do not invent exact view names or parameter names; use descriptive concepts when uncertain. Avoid four paraphrases of the same search. Return a JSON object with a "queries" array of strings. Do not answer the question.""")
bm = MultiQueryTextRetriever(retriever=core["bm"])
vec = MultiQueryEmbeddingRetriever(retriever=core["vec"], query_embedder=core["emb"])
join = DocumentJoiner(join_mode="reciprocal_rank_fusion",top_k=8)
print("EXPANDING WITH",model,flush=True)
t=time.perf_counter()
queries=expander.run(query=q)["queries"]
expansion_seconds=round(time.perf_counter()-t,3)
print("EXPANSION_SECONDS",expansion_seconds,flush=True)
print("QUERIES",json.dumps(queries,ensure_ascii=False),flush=True)
assert isinstance(queries,list) and all(isinstance(x,str) and x.strip() for x in queries)
assert q in queries, "Original query missing"
assert len(queries)==5, "Expected four expansions and original query"
violations=[x for x in queries if x!=q and re.search(r"\bORA-\d{5}\b",x,re.I)]
print("EXPANSION_CODE_VIOLATIONS",violations,flush=True)
assert not violations, "Complementary expansions repeated error codes"
t=time.perf_counter()
b=bm.run(queries=queries,retriever_kwargs={"filters":filt,"top_k":10})["documents"]
v=vec.run(queries=queries,retriever_kwargs={"filters":filt,"top_k":10})["documents"]
fused=join.run(documents=[b,v])["documents"]
retrieval_ms=round((time.perf_counter()-t)*1000,2)
print("RETRIEVAL_MS",retrieval_ms,"BM25",len(b),"VECTOR",len(v),"FUSED",len(fused))
# Preserve the explicit original error anchor independently of RRF.
pattern=re.compile(r"(?<![\w$])ORA-01552(?![\w$])",re.I)
protected=[d for d in core["bm"].run(query="ORA-01552",filters=filt)["documents"] if pattern.search(d.content or "")][:2]
assert protected,"Original error anchor missing; stop"
markers=["ORA-01552","V$PARAMETER","V$ROLLSTAT","V$ROLLNAME","DBA_ROLLBACK_SEGS","UNDO_MANAGEMENT","UNDO_TABLESPACE","ROLLBACK_SEGMENTS"]
def summarize(docs, windows=False):
    rows=[]
    for d in docs:
        assert d.meta.get("product")=="oracle-db" and d.meta.get("version")=="19c"
        content="\n".join(core["win"].run(retrieved_documents=[d],window_size=1)["context_windows"]) if windows else (d.content or "")
        hits=[m for m in markers if re.search(r"(?<![\w$])"+re.escape(m)+r"(?![\w$])",content,re.I)]
        rows.append(dict(id=d.id,file=d.meta.get("file_name"),page=d.meta.get("page_number"),markers=hits,text=content))
    return rows
final=list({d.id:d for d in protected+fused}.values())
out={"expansion_seconds":expansion_seconds,"retrieval_ms":retrieval_ms,"queries":queries,"protected":[d.id for d in protected],"bm25":summarize(b),"vector":summarize(v),"final":summarize(final,True)}
for group in ("bm25","vector","final"):
    print(group,"MARKERS",sorted({m for row in out[group] for m in row["markers"]}))
for row in out["final"]:
    print(row["file"],"PAGE",row["page"],"MARKERS",row["markers"])
import os
os.umask(0o077)
dest=Path("/opt/haystack/benchmark/results")/("hayhooks-native-expansion-v2-"+time.strftime("%Y%m%d-%H%M%S")+".json")
dest.parent.mkdir(parents=True,exist_ok=True)
dest.write_text(json.dumps(out,ensure_ascii=False,indent=2))
print("FINAL_DOCS",len(out["final"]),"FINAL_WORDS",sum(len(row["text"].split()) for row in out["final"]))
print("LOCAL EVIDENCE:",dest)
