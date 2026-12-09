# PostgreSQL VACUUM retrieval isolation — 2026-12-09

Read-only probes using deployed baseline retrieval and AR26-style local BM25 passage selection, without Gemma inference:

- T01 PostgreSQL 18.7 VACUUM VACUUM FULL storage locks availability: relevant command reference pages 2160–2163 selected.
- T02 PostgreSQL 18.7 VACUUM FULL: retrieved table of contents alongside substantive windows; top three passages were substantive, including pages 829–830 and 2165–2166.
- T03 PostgreSQL 18.7 VACUUM FULL disk space exclusive lock: selected pages 829–830 and 2160–2162 with detailed disk reclamation and locking evidence; first two passages identical.
- T04 PostgreSQL 18.7 routine vacuuming reclaiming disk space: selected substantive routine vacuuming passages, pages 828–830.

All four resolved version 18.7 and status retrieved. No evidence of systematic retrieval or second-stage ranking failure. Actual REG01 planner query was not logged; these probes do not reproduce it. Next diagnostic: compare exact effective baseline and candidate plans, retrieval windows and ranked/expanded passages for the same original question. Keep candidate deployment on hold. Do not tune retrieval to this individual question or change indexes/model. Consider splitting scoped improvements from unvalidated general planning/synthesis changes.
