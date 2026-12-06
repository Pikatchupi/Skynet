#!/usr/bin/env python3
"""Read existing mass-screen results without querying or modifying OpenSearch."""
import argparse
import collections
import json
import statistics
from pathlib import Path

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("run",type=Path)
    args=p.parse_args()
    root=args.run
    summary=json.loads((root/"summary.json").read_text())
    dataset=json.loads((root/"dataset.json").read_text())
    profiles=json.loads((root/"profiles.json").read_text())
    rows=[json.loads(line) for line in (root/"evaluations.jsonl").read_text().splitlines() if line.strip()]
    assert len(rows)==len(dataset)*len(profiles)==12000
    by_profile=collections.defaultdict(list)
    for r in rows:
        by_profile[r["profile"]].append(r)
    assert len(by_profile)==300 and all(len(v)==40 and len({r["query_id"] for r in v})==40 for v in by_profile.values())
    def percentile(values,p):
        v=sorted(values)
        return v[(p*len(v)+99)//100-1]
    def metrics(name):
        rr=by_profile[name]
        return dict(profile=name,passed=sum(r["status"]=="PASS" for r in rr),
                    failed=sum(r["status"]=="FAIL" for r in rr),
                    wrong=sum(r["wrong_version"] for r in rr),
                    single=sum(r["best_single_context"]==r["evidence_count"] and not r["wrong_version"] for r in rr),
                    words=statistics.mean(r["words"] for r in rr),
                    p95words=percentile([r["words"] for r in rr],95),
                    maxwords=max(r["words"] for r in rr),
                    p95ms=percentile([r["estimated_ms"] for r in rr],95))
    ms=[metrics(n) for n in by_profile]
    def dominates(a,b):
        aa=(-a["passed"],a["failed"],a["wrong"],a["words"])
        bb=(-b["passed"],b["failed"],b["wrong"],b["words"])
        return all(x<=y for x,y in zip(aa,bb)) and any(x<y for x,y in zip(aa,bb))
    pareto=sorted([m for m in ms if not any(dominates(n,m) for n in ms)],key=lambda r:(-r["passed"],r["failed"],r["words"],r["profile"]))
    def show(m):
        print(f'{m["profile"]:24s} PASS={m["passed"]:2d}/40 FAIL={m["failed"]:2d} WRONG={m["wrong"]:2d} SINGLE={m["single"]:2d} WORDSavg={m["words"]:7.0f} P95={m["p95words"]:6d} MAX={m["maxwords"]:6d} P95est={m["p95ms"]:.2f}ms')
    print("===== PARETO FRONTIER (coverage, failures, version, mean context) =====")
    for m in pareto: show(m)
    print("\n===== BEST UNDER CONTEXT BUDGETS (mean words) =====")
    for budget in [1000,2000,3000,4000,5000,8000,12000,18000,25000]:
        eligible=[m for m in ms if m["words"]<=budget and not m["wrong"]]
        print(f"BUDGET {budget}: ",end="")
        if eligible: show(min(eligible,key=lambda m:(-m["passed"],m["failed"],m["words"])))
        else: print("No candidate")
    names=["U-OO-B3-V3-W1","U-OO-B1-V5-W2","U-EO-B10-V2-W1","U-EE-B5-V10-W1","U-EO-B10-V5-W2","RRF-OO-K5-W1"]
    print("\n===== CANDIDATE DETAILS =====")
    for name in names:
        show(metrics(name))
        for r in by_profile[name]:
            if r["status"]!="PASS":
                print(f'  {r["query_id"]}: {r["status"]} missing={r["missing"]} context={r["context_id"]}')
    print("\n===== DIFFICULT CASES =====")
    for q in dataset:
        rr=[r for r in rows if r["query_id"]==q["id"]]
        counts=collections.Counter(r["status"] for r in rr)
        if counts["PASS"]<150:
            print(q["id"],q["group"],dict(counts))
    print("\n===== ANALYSIS COMPLETED (no retrieval calls) =====")

if __name__=="__main__":
    main()
