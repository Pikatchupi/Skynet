# Checkpoint 2026-12-06 — Hayhooks and model diagnosis

## Operational baseline
CT250 Gemma 26B A4B Q8_0, llama.cpp optimized service, port 8080, context 65536. Restored after GPT-OSS test; user confirmed health ok and exact model via /v1/models. GPT-OSS temporary PID 4324 identified before stop; absence on port 18080 not independently confirmed afterward. No permanent inference unit changes.
CT255 Hayhooks 2.5.0 native wrapper skynet-tecnico on 192.168.0.170:1416; existing OpenSearch index skynet-hs-multi-cosine-v1 (51810 documents), TEI BGE-M3 on CT256 port 6381. Former custom API disabled, not a fallback. CT257 clean Open WebUI 0.13.5. Access restriction/authentication and backup coverage remain pending. No new experimental pipeline deployed.

## Retrieval experiments
- Native query expansion v1: 22.303 s planning, 323 ms retrieval, final 5/8 diagnostic markers despite vector candidates containing 8/8. Marker coverage is not semantic accuracy.
- Fusion/diversity replay: per-query per-retriever top2 reached 7/8 markers at 12087 words; global RRF 5/8 at ~7076 words. V2 expansion worse (4/8).
- GTE TEI rerank: 32.339 s, no clear benefit; not deployed. Temporary foreground process stop not confirmed.
- Pyversity MMR/DPP: best 6/8 markers with GTE DPP; no demonstrated synthesis benefit; not deployed.
- Selection synthesis: diversity, RRF, GTE+DPP all incomplete on ORA-01552 diagnostic SQL.
- Query decomposition v1 commit d53304c, local results /opt/haystack/benchmark/results/query-decomposition-v1-20261206-225040. Four generated responses mean ~79.54 s, mean retrieval 219 ms. QD01 critical unsupported view; QD02 incomplete retention guarantee; QD03 contradiction; QD04 mostly useful but imprecise; QD05 deterministic abstention before inference. Not deployed.
- Exact request evidence committed by user 25f27fd under evidence/20261206-qd-v1. QD01 D3 was manual cover/legal matter, no V$ROLLBACK_SEGMENT anywhere in delivered contexts; planner introduced identifier, synthesis falsely claimed verification. QD02 missing explicit guarantee/space-exhaustion behavior, overlapping D1/D3. QD03 correct exception and ANALYZE distinction present but response contradicted/generalized. QD04 -D semantics present, -d absent; summary mislabeled dependents. Both retrieval and generation limitations demonstrated.

## Frozen evidence comparison
Script probes/frozen-evidence-v1.py commit 6126cbc. Six matching message SHA256 values verified from user logs. Selected existing excerpts, some deliberately incomplete; not a full ideal context or general model certification. Same messages/seed42/max4096, model-specific sampling: Gemma temp1/top_p.95/top_k64/min_p0; GPT-OSS temp.3/top_p1/top_k0/min_p0/repeat1/presence0/frequency0/reasoning high. Different reasoning budget use is a confounder.
Gemma local results /opt/haystack/benchmark/results/frozen-evidence-v1-gemma-20261206-230407.
GPT-OSS local results /opt/haystack/benchmark/results/frozen-evidence-v1-gptoss-20261206-232152.
Manual provisional scores:
| Case | Gemma | seconds | GPT-OSS | seconds |
|---|---|---:|---|---:|
| O01 | correct | 27.261 | truncated, unsupported clone actions | 52.043 |
| O02 | correct | 36.152 | truncated, unsupported view and manual-only claim | 53.088 |
| O03 | correct abstention on missing guarantee detail | 40.704 | length, no visible answer | 52.994 |
| O04 | partial, locking contradiction | 48.881 | length, no visible answer | 53.826 |
| O05 | partial, restart_on interpreted as status | 47.164 | length, no visible answer | 54.715 |
| O06 | correct abstention | 26.375 | stop, invented view columns and SQL | 36.248 |
Gemma 4 correct / 2 partial, 6 stop, mean 37.756 s. GPT-OSS 0 correct, 5 length, 1 stop with critical hallucination, mean 50.486 s. No claim that these scores generalize. Raw responses remain local.
Decision: retain Gemma and existing stack; no further model benchmark or neural reranker tuning by default. Do not deploy decomposition V1. Do not restart custom API.

## Next steps
Freeze model configuration and infrastructure. Prioritize usable technical webchat with existing components. Investigate document structure/selection quality (cover pages, overlapping windows, precise reference lookup) and evidence-grounded answers before further changes. Reuse existing frozen evidence and logs, avoid repeating experiments. Keep local-only scope, no new model/service/core patches. Followup retrieval and native reasoning/usage presentation remain unresolved. Before sharing UI with colleagues, restrict Hayhooks access and review backups/authentication. Memory and web research workflows are subsequent phases, not current prerequisites.

## Cleanup phases 1–2 (latest user-confirmed host output; supersedes earlier process status)
- CT256 GTE temporary process stopped; only BGE-M3 CPU PID 42820 remains on 6381. User reported phase 1 complete (includes removal of GTE model directory and Pyversity packages); phase 2 pip check clean. Keep CPU and GPU TEI. Direct package-absence and model-directory rechecks optional for closure.
- VM254 RAGFlow stopped, onboot0, disk tank-sata03:vm-254-disk-0 22.2 GiB used, 100G provisioned. Not destroyed.
- Custom skynet-rag-api unit disabled and moved to /opt/haystack/retired by phase 2; Hayhooks /v1/models returns skynet-tecnico. No custom API fallback.
- Host memory before 104 GiB used / 83 available; after 60 GiB used / 127 available. Swap29 MiB unchanged.
- CT255 active NVMe root tank-fikwot-rag:subvol-255-disk-0 5.15 GiB used; unused0 SATA tank-sata03:subvol-255-disk-0 3.31 GiB retained pending backup/recovery verification. CT255 onboot0, important startup review pending.
- CT252 old Open WebUI running, onboot1, root12.3 GiB + data2.89 GiB. CT257 new UI running onboot1, root5.46 GiB + data464 KiB. Unique old chats/config/branding/knowledge may remain; do not destroy or assume migration. Candidate reversible shutdown after checking clients and data.
- CT900 Hermes-test stopped, onboot0, 4.27 GiB used. Review purpose before removal.
- PBS unavailable during initial audit; normal powered-off pattern possible, no verified recent backup from this output. No destructive VM/volume/index actions until recovery needs and backup checked. OpenSearch active cosine index 51810 docs preserved; other experimental indexes retained pending dependency/rebuild checks. No new installation or benchmark.
- Next: verify current consumer endpoints/old UI data and backup inventory; reversible stop of old UI if no dependencies; confirm auto-start of retained stack and backup coverage; reconcile central project documents. Research prior to any implementation per ROADMAP methodology.

## UI cutover and cleanup phase 4 — 2026-12-07 CET
CT255 onboot changed to 1, verified. Hayhooks, OpenSearch, TEI CPU active and CT257 health true. Old UI CT252 data: uploads177M, vector_db2.7G, webui.db63M; new CT257 uploads essentially empty, vector_db21K, webui.db37K before cutover. No database or old RAG patch migrated. Preserve old CT252 data until recovery needs reviewed.
Branding assets copied to CT257 only, original new static files backed up. Existing custom loader split into full prank-final and clean version by removing Biometrical prank block. Keep capybara GIF/avatar/logo/favicons and Hello Human greeting. Persistent root aliases bromaon/bromaoff invoke /opt/skynet-branding/apply-biometrical-prank.sh and revert-biometrical-prank.sh. Revert no longer restores old index.html; only loader and cache-busting reference. NPM was still routing to old CT252 before IP swap, explaining apparent mismatch. User confirms completion of IP swap procedure: CT257 new .166 onboot1, CT252 old .172 onboot0 stopped, NPM/DNS unchanged. Exact post-swap command output and visual checks not supplied; verify when necessary. Backup of original pct configs created by procedure under /root/skynet-ip-swap-<timestamp> if executed as supplied. No destructive volume/VM/index removal.
Next: reconcile central documentation and backup coordinator on prxovi1 (not prxsky1); include CT255/256/257, decide retention CT252, confirm usable backups before destructive cleanup. No new RAG installations or benchmarks. Follow AGENTS.md and ROADMAP permanent methodology.

## Backup coordinator update — 2026-12-07 CET
User confirms access through usual domain after CT257 IP cutover. On prxovi1, existing /usr/local/sbin/pbs-nightly.sh originally listed vzdump 102 250 251 252 253 at line50. User reports CONFIGURACION COMPLETADA from supplied procedure replacing list with 102 250 251 253 255 256 257, preserving original script backup and bash syntax check. Full final cron/disabled-marker output not supplied; verify if needed. No manual PBS startup or backup initiated. Last prior log ended 2026-12-06 03:56:12 after verification 19/19 groups TASK OK and safe PBS shutdown; does not establish backups for newly added CTs. Next check actual successful backup of 255/256/257 before destructive cleanup. CT252 excluded from new nightly cycle, retained locally; previous backups subject to retention. RAGFlow and unused SATA volume remain intact, pending recovery/retirement decision. No new experiments or installations.

## Next-session plan — user dissatisfied with practical RAG reliability
The user explicitly notes a full day spent without achieving reliable technical chat. Do not frame infrastructure success as functional acceptance. Read AGENTS.md, PROJECTS.md, CURRENT_STATE.md, ROADMAP.md and this latest checkpoint first; reconcile stale central states. Verify nightly backups and finish only justified cleanup, retaining unique data and rollback until recoverability established. Before proposing any technical change, apply existing ROADMAP methodology: investigate real successful technical-document RAG deployments, reproducible code/configuration, official documentation for installed versions, independent measured results, failure cases and local model constraints. Focus on exact identifiers, document structure, evidence selection, multi-part questions, conversational followups and grounded verification. Exhaust existing Haystack/OpenSearch/TEI/Gemma/Hayhooks capabilities before new dependencies; no speculative installation, model tuning, reindexing or repeated broad benchmarks. Present findings and their applicability/limitations first. Acceptance via small real DBA/Sysadmin tasks in Open WebUI, inspect evidence and final factual correctness, valid read-only SQL, citations and abstention. Preserve current baseline and only incorporate demonstrated improvements; stop and reassess if none. No claim that a reliable assistant is achieved. This is a proposed next-session plan, not completed external research or a scheduled background job.
