# Skynet - Agent capabilities

## Checkpoint 2026-12-06

Model: Gemma 4 26B-A4B Q8_0
Backend: llama.cpp b12413-dd099a6bf
Thinking: enabled
Temperature: 1.0
Context: 65536
MTP: enabled, draft max 3
CPU MoE: enabled

## Controlled probes

- A00: native tool template capabilities confirmed.
- A01: PASS, autonomous native tool call, 6.42 s.
- A02: PASS, simulated evidence consumption, 4.22 s.
- A03-A: CRITICAL FAIL, no search, hallucination, 83.99 s.
- A03-B: PASS preliminary, three autonomous searches.
- A03 synthesis: PARTIAL PASS, 38.90 s.
- Full successful research trajectory: 86.36 s.
- All four SQL queries use fixture-supported views and columns.
- Causal grounding remains incomplete.
- Autonomous termination not tested.
- Statistical reliability not established.
- No real retrieval or web search tested.

## Limitations

Original probes archived without modification.
They retain dependencies and output paths under /tmp.
Evidence is simulated, not independently retrieved.
Random seeds prevent causal attribution to prompt changes.
Native tool support does not guarantee tool compliance.

## Next steps

1. A04: local/web tool selection.
2. Enforce source permissions in the orchestrator.
3. Autonomous termination and search budgets.
4. Real Haystack integration.
5. Real SearXNG integration and page reading.
6. Source comparison and claim-level verification.
7. Repeated multi-domain reliability benchmark.
