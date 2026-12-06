# Checkpoint 2026-12-06 — practical RAG

## Observed results
- Local pilot: 8 executed cases, all completed; retrieval mean approximately 64 ms, generation mean 52 s. Preliminary manual assessment: 4 pass, 2 with caveats, 1 appropriate abstention, 1 incomplete (P04). Not a representative production benchmark.
- Correction replay: `practical-rag-correction-20261206-191051-920300`. C01 partial (two SQL queries, remaining views only described); C02 fail (missed VACUUM truncation ACCESS EXCLUSIVE exception); C03 pass (resisted false UNDO_RETENTION correction); C04 fail (reversed GIN vs existing B-tree/BRIN parallel-build chronology; finish length). Times 74.34, 40.17, 26.96, 111.30 seconds. No new retrieval in this baseline.
- GPT-OSS replay synthesis G2: failed factual attribution/chronology; Gemma restored. Do not equate different task suites or infer general model superiority.

## Next controlled experiment
`rag/agent/probes/practical-rag-iterative-v1.py` reuses exact correction requests, adds local retrieval with fixed manual queries and new N labels, retains original sampling and generation budget. C04 uses locally indexed PostgreSQL documentation in addition to original web evidence. This tests benefit of additional evidence, not autonomous query planning. No index writes, new web calls or service changes. Evaluate source relevance and novelty as well as output. If evidence misses target, classify retrieval failure separately. Raw results remain local.

## Roadmap after experiment
- Integrate local technical RAG with Open WebUI; preserve source attribution and abstention.
- Design persistent shared multiuser memory with permissions, versioning, validated evidence and private/shared separation.
- Evaluate authorized ingestion of historical operational documentation and guard-duty correspondence; deduplicate, track provenance and procedure validity. Keep corporate data within authorized infrastructure; no external disclosure. Start read-only.
- Isolated disposable agent lab; compare Hermes and alternatives using same reproducible tasks. No production credentials or network access from lab.
- Future guard-duty copilot: identify service, select validated procedure, verify current state, execute only authorized actions, objectively verify recovery, escalate failures, capture evidence and reviewed learning. Separate service recovery from root-cause investigation. Automation coverage is a hypothesis, not a measured capability.
- Advanced web research and inference speed remain secondary to reliability.

## Status
Iterative experiment published, not yet executed. This checkpoint is additive; existing global state/roadmap/changelog have not been rewritten.
