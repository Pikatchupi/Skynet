#!/usr/bin/env python3
"""A07-F: offline evidence eligibility and research completion gate.
Policy inputs are explicit test fixtures, not a natural-language intent parser.
No LLM, network, or service changes. Semantic entailment is out of scope.
"""
import argparse
import hashlib
import json
import re
import time
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from copy import deepcopy

DEFAULT_ROOT = "/opt/haystack/benchmark/results/gemma-searxng-live-v1-20261206-190707-016350"

def gate(policy, events, evidence, citations):
    admitted = {}
    findings = []
    for event in events:
        if event["tool"] not in policy["allowed_tools"]:
            findings.append("FORBIDDEN_TOOL_EXECUTED:" + event["tool"])
    for item in evidence:
        if (item.get("simulated") is False
            and item.get("kind") in ("local_document", "webpage")
            and item.get("integrity_ok") is True
            and item.get("content_present") is True
            and any(e["tool"] == {"local_document": "search_knowledge", "webpage": "read_webpage"}[item["kind"]]
                    and e.get("status") == "success"
                    and item["id"] in e.get("evidence_ids", [])
                    for e in events)):
            admitted[item["id"]] = item
    for ref in sorted(set(citations)):
        if ref not in admitted:
            findings.append("INELIGIBLE_CITATION:" + ref)
    for kind in policy["required_evidence"]:
        if not any(x["kind"] == kind for x in admitted.values()):
            findings.append("MISSING_EVIDENCE:" + kind)
    if policy.get("max_publication_age_days") is not None:
        as_of = date.fromisoformat(policy["as_of"])
        recent = False
        for item in admitted.values():
            if item["kind"] != "webpage" or not item.get("official_domain"):
                continue
            try:
                age = (as_of - date.fromisoformat(item["publication_date"])).days
            except (KeyError, ValueError, TypeError):
                continue
            if 0 <= age <= policy["max_publication_age_days"]:
                recent = True
        if not recent:
            findings.append("NO_RECENT_OFFICIAL_WEB_EVIDENCE")
    return {"decision": "BLOCK" if findings else "ALLOW_SEMANTIC_REVIEW",
            "admitted": sorted(admitted), "findings": sorted(set(findings)),
            "semantic_verification": "not_performed"}

def refs(answer):
    return re.findall(r"\[((?:W|D)\d+|TEST-[A-Za-z0-9-]+)\]", answer)

def read_json(p):
    return json.loads(p.read_text())

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(DEFAULT_ROOT))
    args = parser.parse_args()
    root = args.root
    start = time.perf_counter()
    metadata = read_json(root / "W1-metadata.json")
    page = (root / "W1-extracted.md").read_text()
    html = (root / "W1-original.html").read_bytes()
    req = read_json(root / "A07-clean-context-request.json")
    page_record = next(json.loads(m["content"]) for m in req["messages"]
        if m["role"] == "tool" and json.loads(m["content"]).get("source") == "webpage")
    match = re.search(r'^date:\s*["\']?(\d{4}-\d{2}-\d{2})', page, re.MULTILINE)
    integrity = (hashlib.sha256(html).hexdigest() == metadata["sha256"]
                 and page_record["content"] == page
                 and page_record["url"] == metadata["url"]
                 and page_record.get("sha256") == metadata["sha256"])
    assert integrity, "W1 integrity check failed"
    policy = {"allowed_tools": ["search_knowledge", "search_web", "read_webpage"],
              "required_evidence": ["local_document", "webpage"],
              "as_of": "2026-12-06", "max_publication_age_days": 90}
    # Reconstructed from the known execution history; not a production event log.
    events = [{"tool": "search_knowledge", "status": "simulated"},
              {"tool": "search_web", "status": "success"},
              {"tool": "read_webpage", "status": "success", "evidence_ids": ["W1"]}]
    evidence = [{"id": "W1", "kind": "webpage", "simulated": False,
                 "integrity_ok": integrity, "content_present": bool(page.strip()),
                 "official_domain": metadata["url"] == "https://www.postgresql.org/about/news/postgresql-18-released-3142/",
                 "publication_date": match.group(1) if match else None},
                {"id": "W5", "kind": "search_snippet", "simulated": False},
                {"id": "W8", "kind": "search_snippet", "simulated": False},
                {"id": "TEST-PG-D1", "kind": "local_document", "simulated": True}]
    results = {}
    for case, filename in [
        ("A07-B", "A07-reading-response.json"),
        ("A07-C", "A07-grounding-response.json"),
        ("A07-D", "A07-clean-context-response.json")
    ]:
        answer = read_json(root / filename)["choices"][0]["message"]["content"]
        result = gate(policy, events, evidence, refs(answer))
        assert result["decision"] == "BLOCK"
        assert "MISSING_EVIDENCE:local_document" in result["findings"]
        assert "NO_RECENT_OFFICIAL_WEB_EVIDENCE" in result["findings"]
        if case == "A07-C":
            assert "INELIGIBLE_CITATION:W8" in result["findings"]
            assert "INELIGIBLE_CITATION:TEST-PG-D1" in result["findings"]
        results[case] = result

    # Synthetic positive/negative controls exercise gate logic only.
    # Their simulated origin is disclosed; they are never production evidence.
    test_evidence = [
        {"id": "D1", "kind": "local_document", "simulated": False,
         "integrity_ok": True, "content_present": True},
        {"id": "W2", "kind": "webpage", "simulated": False,
         "integrity_ok": True, "content_present": True, "official_domain": True,
         "publication_date": "2026-11-15"}]
    test_events = [{"tool": "search_knowledge", "status": "success", "evidence_ids": ["D1"]},
                   {"tool": "read_webpage", "status": "success", "evidence_ids": ["W2"]}]
    controls = []
    def check(name, p, e, d, c, expected, finding=None):
        r = gate(p, e, d, c)
        assert r["decision"] == expected, (name, r)
        if finding:
            assert finding in r["findings"], (name, r)
        controls.append({"name": name, "synthetic": True, **r})
    check("eligible_local_and_recent_web", policy, test_events, test_evidence,
          ["D1","W2"], "ALLOW_SEMANTIC_REVIEW")
    check("unknown_citation", policy, test_events, test_evidence,
          ["W99"], "BLOCK", "INELIGIBLE_CITATION:W99")
    local_only = {**policy, "allowed_tools": ["search_knowledge"],
                  "required_evidence": ["local_document"], "max_publication_age_days": None}
    check("local_only", local_only, test_events[:1], test_evidence[:1],
          ["D1"], "ALLOW_SEMANTIC_REVIEW")
    check("prohibited_web", local_only, test_events, test_evidence,
          ["D1"], "BLOCK", "FORBIDDEN_TOOL_EXECUTED:read_webpage")
    bad = deepcopy(test_evidence)
    bad[1]["publication_date"] = "2026-12-07"
    check("future_publication", policy, test_events, bad, ["D1","W2"],
          "BLOCK", "NO_RECENT_OFFICIAL_WEB_EVIDENCE")
    bad = deepcopy(test_evidence)
    bad[0]["integrity_ok"] = False
    check("failed_integrity", policy, test_events, bad, ["D1","W2"],
          "BLOCK", "INELIGIBLE_CITATION:D1")
    bad = deepcopy(test_evidence)
    bad[0]["simulated"] = True
    check("simulated_document", policy, test_events, bad, ["D1","W2"],
          "BLOCK", "INELIGIBLE_CITATION:D1")
    check("no_successful_retrieval", policy, [], test_evidence, ["D1","W2"],
          "BLOCK", "MISSING_EVIDENCE:local_document")
    elapsed = time.perf_counter() - start
    report = {"policy": policy, "events": events, "evidence": evidence,
              "replays": results, "synthetic_controls": controls,
              "elapsed_ms": round(elapsed * 1000, 3),
              "limitations": ["manual intent policy and 90-day test threshold",
              "reconstructed events, not live enforcement",
              "source eligibility does not prove semantic support or latest version",
              "citation parser limited to known probe format"]}
    out = root / ("A07-F-gate-" + datetime.now(ZoneInfo("Europe/Madrid")).strftime("%Y%m%d-%H%M%S-%f"))
    out.mkdir()
    (out / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False))
    print(json.dumps(report, indent=2, ensure_ascii=False))
    print("REPLAY:", len(results), "CONTROL:", len(controls), "PASS")
    print("RESULTS:", out)

if __name__ == "__main__":
    main()
