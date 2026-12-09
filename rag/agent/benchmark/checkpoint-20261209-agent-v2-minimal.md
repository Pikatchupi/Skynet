# Minimal V2 candidate — 2026-12-09

Baseline: aaf6220c25d53fdd7475f1d173fff6a794460cc7.
Previous full candidate and regression evidence retained on candidate/agent-v2-diagnostics (b54273d63ac3b47a4cd59459a175ad985cde47bf).

## Planner isolation

Same PostgreSQL 18.7 VACUUM comparison question, fast planning in both variants:
- Baseline 5.26 s, 1 objective, query: differences between VACUUM and VACUUM FULL storage implications locking mechanisms and service availability PostgreSQL 18.7
- Full candidate 5.37 s, 1 objective, query: PostgreSQL 18.7 documentation VACUUM vs VACUUM FULL storage implications locking mechanisms availability

Both returned six windows, including substantive pages 2160–2162, 829–830, 835–836 and 2165–2166. Baseline also returned one table-of-contents window; full candidate two. Exact earlier REG01 query and final ranked passages were not recorded. No proven systematic retrieval failure. Do not change indices or shared retriever.

## Narrow candidate

Derived directly from baseline. Normalize abbreviated ORA identifiers in user messages at chat boundary. Apply previously tested planning guidance only when current question contains a canonical ORA identifier; restore the private planner prompt in finally. Other products retain baseline planner prompt. Increase prose output ceiling to 2048 and log finish_reason. SQL contract unchanged. Defer synthesis because prior regression demonstrated unsupported claims.

This is a narrower experimental variant, not a validated deployment. No global prompt change or new error-specific answers. Normalization is Oracle-specific because only that spelling family was tested. Need regression on same PostgreSQL comparison and follow-up plus ORA-600; compare against current fast baseline, not just historical slow planner. If PostgreSQL baseline itself fails, isolate its passage selection separately. No merge/deploy until reviewed.

## Superseded candidate: normalization only

The narrow candidate 09076b1 produced PostgreSQL baseline 15.257 s (good), candidate 18.586 s (irrelevant wraparound evidence), follow-up 6.372 s (single_view_not_resolved), and ORA-600 31.988 s (official definition and MOS recovered). Both wrappers remained intact. PostgreSQL planning prompts were identical but generated queries differed; no causal link to ORA normalization established. User requested minimal change only. Commit ba0016030d86e1272b6928f8336b1e4ad6fa5bbe restores the baseline wrapper plus exactly one line normalizing abbreviated ORA identifiers in user messages. All planning, token limits, metrics, SQL and synthesis changes deferred. Validate deterministic spelling equivalence and unchanged non-ORA input before deployment; no full benchmark required for this narrow spelling change. End-to-end answer quality is not guaranteed by normalization. No main or deployed changes yet.
