# AR27 — assembly audit and bounded candidate (2026-12-09)

Baseline b90c0349106a250186e09c2170b16e90b47e6716, deployed wrapper SHA-256 10a052030e15cb1b9b1d7a63eb227d6f23a12c6e441aa980e00ec415fb5854d5. Preserve this rollback point.

## Why this is not a new architecture
Reviewed AGENTS, PROJECTS, CURRENT_STATE, ROADMAP, AR06/17/18/19/20/24/25/26 code and commit history. AR10–13 broad synthesis and AR14 validators did not solve semantic failures. AR18 local passage generation passed three directed tasks; AR25 accumulated 10/10 directed outcomes over recovery stages; AR26-G integrated directed replay was not autonomous acceptance. Keep these decisions. Do not remove second BM25, broaden context, add free synthesis, alter sampling/thinking or rebuild RAG. No production changes in AR27.

## Confirmed integration gaps
- search_knowledge returns per-query protected source metadata; AR06 prepare strips it from the shared catalog. Local passage ranking ignores protection. Exact source retrieval is not evidence that the final passage contains the definition.
- AR06 can emit multi-view or no-view SQL goals; the V2 renderer accepts only one view, leading to observed single_view_not_resolved. Preserve strict SQL schema/AST and abstention controls.
- AR26-G literal Cause rendering was specific to ORA-01552. It is not a general validation method; do not hardcode this case into V2.

## Candidate changes, separately committed
- c1517ba: opt-in protected_sources per goal in prepare, without modifying its default return contract. A shared source may be protected in one goal and not another.
- 7b4396f: existing L24 / overlap12 / BM25 / neighbor12 preserved. For explicit user anchors only, rank local candidates and prioritize a passage containing a recognizable ORA catalog entry (heading plus Cause/Action markers), otherwise an exact anchor in a protected source, then fill up to three passages by original BM25. Exact duplicates omitted on anchored path. This is a conservative structural heuristic, not semantic verification, not a guarantee of complete Cause/Action or multi-anchor coverage. Non-anchored path retains original top3 selection.
- 5e729e2: use same view detector for plan compatibility and renderer; if one or more Oracle/PostgreSQL SQL goals are incompatible, make at most one extra planning call limited to those goals. Retain unaffected goals, scope and explicit anchors; reject invalid retry or more than eight goals. SQL renderer, token budget and base planner prompt unchanged. A retry can still omit semantic requirements, and more SQL objectives can add latency; no claim of general SQL capability. Do not treat independent projections as substitutes for requested joins or calculations.

## External references
Haystack native InMemoryBM25Retriever supports top_k and filters:
https://docs.haystack.deepset.ai/docs/inmemorybm25retriever
DocumentSplitter preserves source metadata and supports line splitting:
https://docs.haystack.deepset.ai/docs/documentsplitter
llama.cpp server supports constrained JSON responses (shape, not semantic coverage):
https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md
These are public upstream docs, not proof of behavior of the locally installed builds. Verify on installed Haystack and Gemma.

## Validation gate
887dd77 adds ar27-assembly-check.py. Run from baseline checkout by git show on this branch, without checkout or deployment. Test scope isolation and baseline default preparation; compare same MCP responses with old/new passage selection on already observed ORA and PostgreSQL queries; preserve negative controls and unchanged no-anchor selection. Reuse known incompatible PostgreSQL follow-up plan, stub controls plus one live planning call, inspect whether revised goals preserve required coverage. No answer inference or SQL execution in this diagnostic. Inspect actual passages and plans; if successful, use a small paired end-to-end regression on Oracle, PostgreSQL and a negative. No promotion without review. Do not rerun previous AR01–AR26 experiments. Results pending; no claim of validation.

No new package, index, service, global prompt or model changes. Branch only; main remains baseline. Raw AR26 traces reside in CT255 and have not all been independently re-read in this chat.

## Execution checkpoint — 2026-12-09
- 5238507 fixes only synthetic MCP fixture (missing isError); initial e684b60 stopped before inference/retrieval, deployment and checkout intact.
- Same-retrieval control at 5238507: PASS per-goal protection isolation and unchanged default contract. A1 ORA-00600 no version: both selectors retrieve official 19c Error Messages pp.2118–2120, candidate moves definition (Cause, Action, MOS 600.1 and 411.1) to first position instead of PRVE mention pp.5067–5069. Same three overlapping/distractor passages, different order; no demonstrated generation improvement yet. A2 explicit 19c retains official entry. A3 ORA-01552 preserves official entry pp.2203–2205; unrelated clone entries still forwarded. A4 ORA-99999 missing_exact; neither variant forwards evidence. A5/A6 PostgreSQL non-anchored selection identical on same evidence; A5 relevant VACUUM docs, A6 retains existing TOC/wraparound relevance defect. No reindex or change in retrieval corpus.
- SQL stub checks passed; first live retry rejected without metrics, cause unknown (exception hidden). 456beee adds --sql-only and tracing, no candidate code change. Live replay /tmp/skynet-ar27-sql-ekxe5x18: completed, 740 input tokens (735 cached), 290 output, 6.32s, budget fits. Retry accepted, SQL view count 2 -> 1 (pg_stat_all_tables). However emits a SELECT as the search query (not executed), asks for n_live_tup/n_dead_tup/last_vacuum/last_analyze without explicitly requesting relation identity, and reintroduces previous VACUUM vs VACUUM FULL objective instead of interpretation. Structural recovery demonstrated in one run, semantic completeness and reliability not established. Do not equate compatible view count with diagnostic success. No SQL generated by renderer or executed in this control. Checkout and deployment hashes unchanged.
- 49ab1e1 adds --functional to the existing runner. Next: use current candidate in memory, candidate prepare override and existing dependencies. Four turns: ORA-600, PostgreSQL comparison and actual conversational follow-up, ORA-99999 negative. Print effective plans/status and answers, save private retrieval traces. Compare to already archived baseline outputs (not a paired deterministic A/B of autonomous planning). No repeat of passage/SQL-only diagnostics. Review actual usefulness and fidelity, including table identification, SQL interpretation and safe abstention. If regression or incomplete output persists, do not promote both adjustments as validated; consider separating the independently tested ranking change from SQL retry. No further code changes to either candidate component at this checkpoint. Main and live service remain b90c034. 
