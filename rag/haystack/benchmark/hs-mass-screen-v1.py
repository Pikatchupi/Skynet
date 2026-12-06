#!/usr/bin/env python3
"""Development screening, not an independent holdout or semantic acceptance test."""
import argparse
import csv
import gzip
import itertools
import json
import re
import statistics
import time
from collections import defaultdict
from copy import deepcopy
from datetime import datetime
from pathlib import Path

from haystack_integrations.document_stores.opensearch import OpenSearchDocumentStore
from haystack_integrations.components.retrievers.opensearch import (
    OpenSearchBM25Retriever, OpenSearchEmbeddingRetriever,
)
from haystack_integrations.components.embedders.huggingface_api import HuggingFaceAPITextEmbedder
from haystack.components.retrievers import SentenceWindowRetriever
from haystack.components.joiners import DocumentJoiner


def normalize(text):
    return re.sub(r"\s+", " ", text).casefold()


def deduplicate(docs):
    return list({d.id: d for d in docs}.values())


def p95(values):
    values = sorted(values)
    return values[(95*len(values)+99)//100-1]


def write_json(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tei-url", default="http://192.168.0.171:6380")
    parser.add_argument("--results", type=Path, default=Path("/opt/haystack/benchmark/results"))
    parser.add_argument("--dataset", type=Path, default=Path(__file__).parent/"datasets/mass-screen-v1.json")
    args = parser.parse_args()
    tests = json.loads(args.dataset.read_text(encoding="utf-8"))
    K = [1, 2, 3, 5, 10]
    languages = ["OO", "EO", "EE"]
    profiles = []
    for lang, kb, kv, radius in itertools.product(languages, K, K, [0,1,2]):
        profiles.append(dict(name=f"U-{lang}-B{kb}-V{kv}-W{radius}", mode="union", lang=lang, kb=kb, kv=kv, radius=radius))
    for lang, k, radius in itertools.product(languages, K, [0,1,2]):
        profiles.append(dict(name=f"RRF-{lang}-K{k}-W{radius}", mode="rrf", lang=lang, k=k, radius=radius))
    for mode, k, radius in itertools.product(["BM25","VECTOR"], K, [0,1,2]):
        profiles.append(dict(name=f"{mode}-OO-K{k}-W{radius}", mode=mode, lang="OO", k=k, radius=radius))
    assert len(tests)==40 and len(profiles)==300
    store = OpenSearchDocumentStore(hosts="http://127.0.0.1:9200", index="skynet-hs-multi-v1", embedding_dim=1024, use_ssl=False, verify_certs=False)
    assert store.count_documents()==51810
    bm25 = OpenSearchBM25Retriever(document_store=store, top_k=10)
    vector = OpenSearchEmbeddingRetriever(document_store=store, top_k=10, efficient_filtering=True)
    embedder = HuggingFaceAPITextEmbedder(api_type="text_embeddings_inference", api_params={"url":args.tei_url}, token=None, truncate=False)
    window = SentenceWindowRetriever(document_store=store, window_size=1)
    joiner = DocumentJoiner(join_mode="reciprocal_rank_fusion", weights=[0.5,0.5], top_k=10)
    embedder.run(text="Database administration")
    run = args.results / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    run.mkdir(parents=True, exist_ok=False)
    write_json(run/"dataset.json", tests)
    write_json(run/"profiles.json", profiles)
    write_json(run/"run-config.json", {"tei_url":args.tei_url, "index":"skynet-hs-multi-v1", "chunks":51810, "efficient_filtering":True, "candidate_depth":10, "metric":"provisional-substring-v1"})
    results = defaultdict(list)
    context_count = 0
    started = time.perf_counter()
    print(f"===== SKYNET MASS SCREEN V1 =====\nQueries: {len(tests)} | Profiles: {len(profiles)} | Evaluations: {len(tests)*len(profiles)}\nResults: {run}", flush=True)

    with gzip.open(run/"contexts.jsonl.gz","wt",encoding="utf-8") as cf, open(run/"evaluations.jsonl","w",encoding="utf-8") as rf:
        for q in tests:
            filters = {"operator":"AND","conditions":[{"field":"meta.product","operator":"==","value":q["product"]},{"field":"meta.version","operator":"==","value":q["version"]}]}
            retrieval = {}
            for query in dict.fromkeys([q["original"],q["english"]]):
                t=time.perf_counter()
                a=bm25.run(query=query, filters=filters)["documents"]
                tb=time.perf_counter()-t
                t=time.perf_counter()
                emb=embedder.run(text=query)["embedding"]
                b=vector.run(query_embedding=emb, filters=filters)["documents"]
                tv=time.perf_counter()-t
                retrieval[query]=(a,b,tb,tv)
            ao,bo,tbo,tvo=retrieval[q["original"]]
            ae,be,tbe,tve=retrieval[q["english"]]
            sources={"OO":(ao,bo,tbo,tvo),"EO":(ae,bo,tbe,tvo),"EE":(ae,be,tbe,tve)}
            rrf={}
            for lang,(a,b,tb,tv) in sources.items():
                t=time.perf_counter()
                docs=joiner.run(documents=[deepcopy(a),deepcopy(b)])["documents"]
                rrf[lang]=(docs,time.perf_counter()-t)
            cache={}
            counts=defaultdict(int)
            expected=[normalize(x) for x in q["evidence"]]
            for p in profiles:
                a,b,tb,tv=sources[p["lang"]]
                radius=p["radius"]
                t=time.perf_counter()
                if p["mode"]=="union":
                    docs=deduplicate(a[:p["kb"]]+b[:p["kv"]])
                    base=tb+tv
                elif p["mode"]=="rrf":
                    joined,tj=rrf[p["lang"]]
                    docs=joined[:p["k"]]
                    base=tb+tv+tj
                elif p["mode"]=="BM25":
                    docs=a[:p["k"]]
                    base=tb
                else:
                    docs=b[:p["k"]]
                    base=tv
                selection=time.perf_counter()-t
                key=(radius,tuple(d.id for d in docs))
                if key not in cache:
                    t=time.perf_counter()
                    contexts=window.run(retrieved_documents=docs,window_size=radius)["context_windows"] if radius and docs else [d.content for d in docs]
                    expansion=time.perf_counter()-t
                    context_count+=1
                    cid=f"C{context_count:06d}"
                    normalized=[normalize(c) for c in contexts]
                    combined=" ".join(normalized)
                    missing=[x for x,n in zip(q["evidence"],expected) if n not in combined]
                    single=max((sum(n in c for n in expected) for c in normalized),default=0)
                    words=sum(len(c.split()) for c in contexts)
                    cache[key]=(cid,expansion,missing,single,words)
                    cf.write(json.dumps({"context_id":cid,"query_id":q["id"],"radius":radius,"anchors":[{"id":d.id,"meta":d.meta} for d in docs],"contexts":contexts},ensure_ascii=False)+"\n")
                cid,expansion,missing,single,words=cache[key]
                wrong=sum(d.meta.get("version")!=q["version"] or d.meta.get("product")!=q["product"] for d in docs)
                status="FAIL" if wrong or len(missing)==len(expected) else "PARTIAL" if missing else "PASS"
                row=dict(query_id=q["id"],group=q["group"],profile=p["name"],status=status,missing=missing,best_single_context=single,evidence_count=len(expected),hits=len(docs),words=words,estimated_ms=(base+selection+expansion)*1000,wrong_version=wrong,context_id=cid,anchor_scores=[{"id":d.id,"score":d.score} for d in docs])
                results[p["name"]].append(row)
                rf.write(json.dumps(row,ensure_ascii=False)+"\n")
                counts[status]+=1
            print(f"{q['id']} | {q['group']:14s} | PASS={counts['PASS']:3d}/300 | PARTIAL={counts['PARTIAL']:3d} | FAIL={counts['FAIL']:3d} | UniqueContexts={len(cache)}",flush=True)

    language_ids={q["id"] for q in tests if q["original"]!=q["english"]}
    summary=[]
    for name,rows in results.items():
        langs=[r for r in rows if r["query_id"] in language_ids]
        summary.append(dict(
            profile=name,
            **{"pass":sum(r["status"]=="PASS" for r in rows)},
            partial=sum(r["status"]=="PARTIAL" for r in rows),
            fail=sum(r["status"]=="FAIL" for r in rows),
            development_pass=sum(r["status"]=="PASS" and r["group"]=="development" for r in rows),
            log_pass=sum(r["status"]=="PASS" and r["group"]=="synthetic-log" for r in rows),
            language_pass=sum(r["status"]=="PASS" for r in langs),
            language_total=len(langs),
            single_context_pass=sum(r["best_single_context"]==r["evidence_count"] and not r["wrong_version"] for r in rows),
            avg_words=round(statistics.mean(r["words"] for r in rows)),
            median_ms=round(statistics.median(r["estimated_ms"] for r in rows),2),
            p95_ms=round(p95([r["estimated_ms"] for r in rows]),2),
            wrong_version=sum(r["wrong_version"] for r in rows),
            pending=[r["query_id"] for r in rows if r["status"]!="PASS"]))
    summary.sort(key=lambda r:(r["wrong_version"],-r["pass"],r["fail"],r["avg_words"]))
    write_json(run/"summary.json",summary)
    with open(run/"summary.tsv","w",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(summary[0]),delimiter="\t")
        writer.writeheader()
        writer.writerows(summary)
    def show(r):
        print(f"{r['profile']:23s} | PASS={r['pass']:2d}/40 | DEV={r['development_pass']:2d}/28 | LOG={r['log_pass']:2d}/12 | LANG={r['language_pass']:2d}/{r['language_total']} | SINGLE={r['single_context_pass']:2d}/40 | FAIL={r['fail']:2d} | Words={r['avg_words']:5d} | P95est={r['p95_ms']:6.2f}ms")
    by_name={r["profile"]:r for r in summary}
    print("\n===== TOP 20 GLOBAL =====")
    for r in summary[:20]: show(r)
    print("\n===== BEST BY LANGUAGE AND MODE =====")
    for mode in ["U-","RRF-"]:
        for lang in languages: show(next(r for r in summary if r["profile"].startswith(mode+lang+"-")))
    for mode in ["BM25-","VECTOR-"]: show(next(r for r in summary if r["profile"].startswith(mode)))
    print("\n===== MATCHED LANGUAGE COMPARISON =====")
    for k in K:
        for lang in languages: show(by_name[f"U-{lang}-B{k}-V{k}-W1"])
    print("\n===== HISTORICAL BASELINES =====")
    for name in ["BM25-OO-K5-W1","RRF-OO-K5-W1","U-OO-B2-V2-W1","U-OO-B3-V3-W1","U-OO-B5-V5-W1"]: show(by_name[name])
    print("\n===== TOP 5 PENDING CASES =====")
    for r in summary[:5]: print(r["profile"],"| Pending:",", ".join(r["pending"]) or "None")
    total=sum(map(len,results.values()))
    assert total==12000
    print(f"\nTotal evaluations: {total}\nUnique contexts: {context_count}\nElapsed: {time.perf_counter()-started:.2f} s\nResults: {run}\n===== MASS SCREEN COMPLETED =====")


if __name__=="__main__":
    main()
