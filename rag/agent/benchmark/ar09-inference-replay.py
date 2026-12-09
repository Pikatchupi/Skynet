#!/usr/bin/env python3
"""Replay frozen AR08 review, changing only DRY and reasoning budget. No retrieval."""
import argparse
import copy
import hashlib
import json
from pathlib import Path
import runpy
import tempfile
from time import monotonic
from urllib.request import urlopen

PROFILES = {"A": (0.0, -1), "B": (0.8, -1), "C": (0.0, 2048), "D": (0.8, 2048)}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profiles", nargs="+", choices=PROFILES, default=list(PROFILES))
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--preflight-only", action="store_true")
    args = parser.parse_args()
    c = runpy.run_path(str(Path(__file__).with_name("ar04-controls-replay.py")))
    call = c["call"]
    base = Path("/tmp/skynet-ar08-4yovqs7g/review-request.json")
    data = base.read_bytes()
    frozen = json.loads(data)
    assert frozen["max_tokens"] == 4096
    assert frozen["chat_template_kwargs"]["enable_thinking"] is True
    assert "EVIDENCIA DEL PRIMER TURNO" in frozen["messages"][-1]["content"]
    with urlopen(c["MODEL_SERVER"] + "/props", timeout=15) as response:
        props = json.load(response)
    context = props["default_generation_settings"]["n_ctx"]
    assert props["total_slots"] == 1
    out = Path(tempfile.mkdtemp(prefix="skynet-ar09-"))
    def save(name, value):
        (out / (name + ".json")).write_text(json.dumps(value, ensure_ascii=False, indent=2))
    print("RESULTS:", out, flush=True)
    save("manifest", {"archive": str(base), "sha256": hashlib.sha256(data).hexdigest(),
                      "seed": args.seed, "profiles": args.profiles, "props": props})
    rows = []
    for name in args.profiles:
        dry, budget = PROFILES[name]
        payload = copy.deepcopy(frozen)
        payload.update(seed=args.seed, dry_multiplier=dry, reasoning_budget_tokens=budget)
        save(name + "-request", payload)
        tokens = call("/v1/chat/completions/input_tokens", payload)["input_tokens"]
        assert tokens == 28092, f"Unexpected frozen input size: {tokens}"
        assert tokens + payload["max_tokens"] <= context
        print(name, "PREFLIGHT", tokens, "CONTEXT", context, "DRY", dry, "BUDGET", budget, flush=True)
        if args.preflight_only:
            continue
        start = monotonic()
        response = call("/v1/chat/completions", payload)
        seconds = round(monotonic() - start, 3)
        save(name + "-response", response)
        choice = response["choices"][0]
        msg = choice["message"]
        content = msg.get("content") or ""
        reasoning = msg.get("reasoning_content") or ""
        try:
            decision = json.loads(content)
        except (ValueError, TypeError):
            decision = None
        valid = (isinstance(decision, dict) and set(decision) == {"checks", "searches"}
                 and isinstance(decision["checks"], list) and 1 <= len(decision["checks"]) <= 6
                 and isinstance(decision["searches"], list) and len(decision["searches"]) <= 3
                 and all(isinstance(s, str) and s.strip() and len(s) <= 500
                         for s in decision["checks"] + decision["searches"]))
        row = {"profile": name, "seconds": seconds, "finish": choice["finish_reason"],
               "usage": response.get("usage"), "reasoning_chars": len(reasoning),
               "content_chars": len(content), "valid_decision": valid,
               "decision": decision, "content": content}
        rows.append(row)
        save("summary", rows)
        print(json.dumps(row, ensure_ascii=False, indent=2), flush=True)
    print("RESULTS:", out, flush=True)

if __name__ == "__main__":
    main()
