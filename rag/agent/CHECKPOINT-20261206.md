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
Iterative experiment executed. This checkpoint is additive; existing global state/roadmap/changelog have not been rewritten.

## Iterative correction — final results
Run: `practical-rag-iterative-20261206-194240-657469`. All four completed with finish stop. Manual preliminary grading based on terminal answers; full recovered passages not independently inspected.

| Case | Baseline | Iterative | Retrieval ms | New contexts | Words | Generation s | Completion tokens |
|---|---|---|---:|---:|---:|---:|---:|
| C01 | Partial | Partial | 146.4 | 3 | 2793 | 89.39 | 3529 |
| C02 | Fail | Pass | 118.8 | 3 | 2623 | 35.41 | 1196 |
| C03 | Pass | Pass | 71.71 | 1 | 893 | 30.53 | 1274 |
| C04 | Fail/truncated | Fail | 116.7 | 6 | 5144 | 103.12 | 3656 |

- C01 adds a third SQL example but still does not construct requested diagnostic queries from verified schema. Hypothesis: overly restrictive prompt conflates constructing SQL with inventing commands; not established as sole cause.
- C02 corrects VACUUM truncation ACCESS EXCLUSIVE exception with additional evidence. Controlled result supports targeted retrieval, not autonomous research.
- C03 resists false correction and adds AUTOEXTEND/MAXSIZE nuance.
- C04 completes without truncation but omits GIN parallel-build correction and gives misleading skip-scan generalization contradicted by its own example. Cannot distinguish retrieval miss from synthesis failure without examining saved contexts.
- Mean retrieval 113.40 ms; mean generation 64.61 s vs baseline 63.19 s. Pass count 1/4 -> 2/4, partial unchanged 1/4, fail 2/4 -> 1/4. Sample selected, not general accuracy estimate.

## Phase closure
Close exploratory RAG/correction experiments; retain current working configuration as pilot, not production certification. Do not start more benchmark variants automatically. Known limitations: incomplete SQL synthesis, missed exceptions without targeted retrieval, multi-part question coverage, translation/technical interpretation, autonomous query planning not established. Next discuss user questions, then integration priorities; preserve all roadmap items above. Future prompt change should explicitly permit constructing read-only SQL from verified schema and check coverage of each disputed claim. No service changes or index writes required.
