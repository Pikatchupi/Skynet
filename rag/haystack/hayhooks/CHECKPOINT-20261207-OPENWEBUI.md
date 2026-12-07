# Skynet - Open WebUI operational integration
Date: 2026-12-07
Baseline: a8c52d1
Status: VALIDATED - supervised operation

## Architecture

- CT250: llama.cpp, Gemma 4 26B A4B IT Q8_0.
- Context: 65536 tokens.
- CPU MoE, MTP speculative decoding enabled.
- CT255: Haystack / Hayhooks.
- CT256: TEI embeddings.
- CT257: Open WebUI clean deployment.
- CT252: previous Open WebUI, preserved and stopped.

## User-facing models

- Skynet Chat (skynet-chat): direct Gemma inference.
- Skynet Tecnico (skynet-tecnico-rag):
  Hayhooks skynet-tecnico-v2.1.
- Both profiles tested with a non-admin user.
- Clean model selector validated.

## Generation control incident

- llama.cpp task 19958 exceeded 44950 decoded tokens
  for a simple tortilla question.
- Effective max_tokens and n_predict were -1.
- Service restarted successfully to recover the slot.
- Root cause of runaway generation remains unconfirmed.
- Skynet Chat max_tokens set to 8192.
- Effective server parameters verified:
  max_tokens=8192, n_predict=8192.
- No changes to inference engine configuration.

## Open WebUI optimization

Global administration settings:

- Title Generation: OFF.
- Tags Generation: OFF.
- Follow Up Generation: OFF.
- Autocomplete Generation: OFF (unchanged).
- Retrieval Query Generation: ON (unchanged).
- Context Compaction: OFF (unchanged).
- Local and External Task Model: Current Model.

Before:
- Four observed inference tasks.
- Approximately 99 seconds total engine occupation.
- Main response: 1302 tokens, 53.79 tokens/s.

After:
- Single inference task: 1493.
- Engine occupation: 26.79554 seconds.
- Main response: 1407 tokens, 53.10 tokens/s.
- No truncation.
- Slot released successfully.
- No auxiliary title, tags or follow-up results.

Observed occupation reduction: approximately 73%.
Single-case measurement, not a concurrency benchmark.

## Technical RAG validation

Non-admin user, Skynet Tecnico:

Query:
Explícame cuál es la causa oficial del error ORA-01552
en Oracle 19c y qué acción recomienda la documentación oficial.

Hayhooks audit:
- Pipeline: skynet-tecnico-v2.1.
- Product filter: oracle-db.
- Version filter: 19c.
- Protected anchor: ORA-01552.
- Adaptive decision: bypass.
- Missing anchors: none.
- Retrieved evidence sources: 6.
- Retrieval elapsed: 78.15 ms.
- HTTP status: 200.
- Stream finished: 53175.08 ms.

D1:
oracle-db_19c_error-messages_E95938-07.pdf
Main physical page: 2204.
Window pages: 2203, 2204, 2205.

Response:
- Correct official cause and actions.
- Correct conditional distinction for cloned databases.
- Correct document and page references.
- Completed successfully.
- Usage accounting incomplete.

## Known limitations and technical debt

- Investigate original runaway generation.
- Verify cancellation propagation from Open WebUI.
- Evaluate server-side generation limits.
- Evaluate multi-user concurrency and queue management.
- Restore auxiliary UI functions using a lightweight
  dedicated model when appropriate.
- Improve RAG token usage accounting.
- Improve complementary evidence retrieval for diagnostics.
- Improve deterministic citation validation.
- Complete security and access-control hardening.

These items remain open. The deployment is validated
for supervised operation, not unrestricted autonomous use.

## Next phase

Web search, document reading, source verification and
cross-checking with local knowledge.

Reuse existing agent probes and recorded results before
developing new implementations.

Do not reopen completed RAG benchmarks without justification.

Later:
- Agent and tool integration.
- Qwen4 35B MoE evaluation for Skynet 3.0.
- Strata and inference performance optimization.
