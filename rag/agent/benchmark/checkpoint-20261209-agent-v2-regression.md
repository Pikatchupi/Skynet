# Candidate regression — 2026-12-09

Candidate tested: a072343590ad1c42964cfc7415c3b87dd35465a9.
Baseline checkout and deployed wrapper SHA-256 verified intact after test.

| Case | Baseline seconds | Candidate seconds | Candidate objectives | Assessment |
|---|---:|---:|---:|---|
| REG01 PostgreSQL 18.7 VACUUM vs VACUUM FULL | 83.336 | 24.384 | 1 | Fail |
| REG02 follow-up read-only SQL and interpretation | 16.528 (regenerated baseline) | 26.617 | 2 | Partial |
| REG03 ORA-600 | 64.890 | 33.911 | 2 | Pass for observed improvement |

All eight candidate generations reported finish_reason stop (2 + 3 + 3). Some requests benefited from cached input; latency comparisons are descriptive, not controlled throughput measurements.

REG01: selected passage(s) from physical pages 25–26 (table of contents). Baseline previously obtained relevant passages from pages 835–836 and 2160–2163. Candidate synthesis incorrectly generalized missing passage content to the whole PDF and introduced details absent from the objective answer. Exact planner query, full retrieved windows and local passage ranking were not recorded. Do not attribute this regression to a specific component without isolating the stages.

REG02: two near-duplicate deterministic SELECT projections on pg_stat_all_tables, valid-looking identifiers but no database execution. Synthesis supplies interpretation not explicitly present in the intermediate blocks and incorrectly treats dead/live tuple ratio as physical bloat or proof maintenance is required. Estimates alone do not establish this. Version 18.7 preserved. No schema expansion authorized.

REG03: reproduced official ORA-00600 definition, MOS Note 600.1 and missing first argument/version. Residual issues include imprecise ADR base vs trace directory distinction, mixed documentary versions without requested version, and unnecessary detail. Candidate planning 5.15 s, retrieval 0.148 s, total 33.911 s.

## Decision
Hold merge/deploy. Preserve baseline. Next: isolate planner queries, full retrieval windows and second-stage BM25 passages for PostgreSQL, compare direct searches with single variable changes; restrict synthesis to supported material and explicit evidence gaps. Avoid error-specific tuning of the shared retriever. No reindex/model changes indicated.
