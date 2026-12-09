# Agent V2 diagnostic candidate — 2026-12-09

Baseline: aaf6220c25d53fdd7475f1d173fff6a794460cc7.
Baseline wrapper SHA-256: f6e7c0fb6a706b682b278d5b7d874d3b1af291348ef1b192ece30405b907b42a.
The repository and deployed wrappers matched this hash; Hayhooks was active.

## Observed isolated experiment (not a benchmark)

Question: `como resuelvo un ora-600`.

| Metric | Baseline | In-memory experiment |
|---|---:|---:|
| Total seconds | 64.89 | 41.07 |
| Planning seconds | 10.36 | 6.54 |
| Retrieval/preparation seconds | 0.324 | 0.189 |
| Objectives | 4 | 2 |
| Incomplete objectives | 1 | 0 |

Baseline O03 reached 1024 completion tokens and was rejected as incomplete; its exact finish_reason was not logged. The in-memory experiment retrieved the official error definition and MOS 600.1, requested the first argument and exact database version, and produced a final synthesis. All three generation finish reasons were stop. The original wrapper hash was verified unchanged.

The experimental modifications were combined, not isolated A/B tests. They do not prove a specific change caused the improvement or that 2048 tokens are necessary.

## Candidate

- Canonicalize abbreviated ORA identifiers in user messages within this wrapper only.
- Add diagnostic prioritization to the planner's private runpy namespace; benchmark defaults untouched.
- Increase prose generation ceiling from 1024 to 2048; retain structured SQL ceiling of 512.
- Record finish_reason.
- Append a synthesis while preserving original objective blocks and source lists.
- Keep existing SQL schema/renderer, product/version guards, retrieval, model and indices unchanged.

The synthesis is prompted not to introduce SQL, unsupported facts, versions or sources. This is not a semantic validator. Retain the intermediate evidence for manual validation. No deployment or main-branch change is authorized by this checkpoint.

## Regression gate (pending)

Run candidate without deployment using the existing Haystack and Gemma services, with no concurrent model traffic:
1. PostgreSQL 18.7 VACUUM vs VACUUM FULL: storage, locks, availability, consolidated answer, source scope.
2. Follow-up asking for read-only SQL and interpretation: retain PostgreSQL 18.7, keep documented view/columns and deterministic SQL rendering, explain limitations and interpret metrics without unsupported claims.
3. ORA-600 repeat against candidate: compare official definition, MOS 600.1, missing information and time; check no truncation.
4. Verify baseline checkout and deployed wrapper remain unchanged.

Review outputs and any incomplete/synthesis errors before merging or deploying. No new service is required if the candidate is accepted; use the existing V2 deployment procedure with rollback to the baseline. Do not remove SQL safeguards to improve completeness.
