# Herminio — OPO01 checkpoint (2026-12-15)

LAB / POC, not production acceptance. Real Windows laptop, official Hermes Desktop 1.0.4, local execution. No custom agent or new model. OW01–OW06 remain unchanged. Prior handoff: research/HANDOFF-20261215-HERMES-WINDOWS-LAB.md (different machine, VM103).

## Configuration and functional evidence
- Main custom provider Skynet: http://192.168.0.164:8134/v1, qwen4-base, Chat Completions, low reasoning. Server context 65536; effective Desktop context override not independently audited. Terminal native execution verified.
- Vision auxiliary: Skynet Vision, http://192.168.0.167:8080/v1, /opt/modelos/lfm/LFM2.5-VL-3B-Q4_K_M.gguf, context 8192. Hórreo photo functional PASS, ~113 s, minor visual inaccuracies; backend attribution not independently traced.
- Hound native remote HTTP MCP http://192.168.0.173:8765/mcp, Bearer configured, four tools. Native web search/extract disabled; browser retained. PostgreSQL official-source test functional, degraded search and 404s observed; no claim of perfect retrieval or exclusive local processing. CT259 stable version not upgraded. Upstream PRs #521 and #522 merged and included in DonSeTch v5.7.15; clean-install upgrade deferred.
- QMD native remote HTTP MCP http://192.168.0.165:8181/mcp, no auth, five read-only tools. CT251 nftables allow TCP8181 from 192.168.0.0/23 and loopback, drop others; /etc/skynet/qmd-mcp.nft updated with backup, no service restart/reindex. Access from laptop verified, second LAN not independently tested. Trusted LAB only. 44 PDF sources, 11 collections, ~118805 chunks; OPO corpus not indexed.
- QMD ORA-01552: original unrestricted query ~57.8 s, whole task ~90.5 s; explicit lexical query oracle-19c, limit5, rerank false ~0.404 s, whole task ~15.6 s. Correct source and cause/action retrieved. PDF index 2204, printed page not independently checked. Native qmd-retrieval skill created: exact identifiers lex-first, limit5, rerank false; restrict collection when known, escalate semantic/rerank only if needed, describe tools rather than guess, retrieve full passage and cite original, no redundant disk/web searches for QMD-indexed documents. New-chat autonomous skill use ~24.2 s, query ~2.33 s, no local file/web search. Semantic fallback not validated.
- Native memory and context engine; persistent memory and USER.md on, compression on. LAB settings: memory8000 chars, user profile4000, compression threshold0.65, target0.2, protected recent20, timeout240 s, Codex auto-raise off. Long compression quality not fully validated. Removed misleading Oracle-specific user memory created during test; retained skills.
- Named Herminio via native UI; Spanish, friendly, rigorous, local-first assistant; profile contains user-approved preferences and study goal (personal details omitted from repo). SOUL revision proposed, final file not independently read back. Smart approval retained, not a security boundary; approval auxiliary Skynet proposed, effective selection not independently verified. Image generation/mobile disabled.
- Native Microsoft Office and PDF skills: four OSI deliverables created (DOCX, XLSX, PPTX, PDF); functional acceptance, formatting and technical details require improvement, Excel not independently inspected in this checkpoint. Managed documents environment used; repeated environment setup and installation messages observed, approval policy audit pending. No claim of full visual validation.
- Working directory preference: Windows Documents/Herminio, resolve actual known folder; existing Skynet-LAB moved there. Fresh conversation correctly selected habitual folder and produced rice pudding DOCX per session report. Functional PASS for preference persistence, not filesystem isolation. Long-chat fabada DOCX created; observed ~224 s reported total vs ~105 s fresh chat; timings approximate. Chinese text leakage corrected autonomously in rice pudding spec; Windows POSIX path error retried. No compression in fresh chat. No personal documents or secrets committed.

## OPO01-L2–L4: Basalt latency investigation
CT250 Basalt 0.7.2 commit 4dfb546fd5, B15-D Swift Qwen4 35B A3B UD-Q4_K_XL, DFlash2, spec8, ctx65536, KV int8. Service skynet-inference.service. Original config /root/skynet-lab/b15d-operational.json unchanged. Request r_0190 prompt13781/reused13745, prompt_ms344.9, TTFT46.28 s, duration47.4 s, output83, 71.4 t/s. Queue suspected, reproduced by direct API benchmark. No proof of origin of every competing request.
One-slot baseline vs two slots: same prompts, low reasoning, stream true, short max64, long max4096, short starts 2 s after long.
| Metric (seconds) | 1 slot | 2 slots |
|---|---:|---:|
| Solo TTFT | 0.253 | 0.473 |
| Solo total | 0.431 | 0.609 |
| Long TTFT | 0.241 | 0.264 |
| Long total | 41.830 | 39.861 |
| Concurrent short TTFT | 28.837 | 0.094 |
| Concurrent short total | 39.881 | 0.314 |
Observed queue depth 1 vs 0; active slots 1 vs 2. Short TTFT reduction 99.67%, ~307x. Single run per setting, stochastic output, no statistical claim. One-slot short emitted some content before long completed, then both ended nearly together; exact scheduler behavior unresolved. Two-slot startup succeeded, logs: elastic KV 0.1/1.6GiB, slots2, ceiling131072, each up to65536, weights cuda0 13.5GiB RAM9.0GiB n-gram10.7GiB. Actual simultaneous full-context capacity not tested.
Current experimental override /etc/systemd/system/skynet-inference.service.d/90-lab-concurrency.conf:
    [Service]
    ExecStart=
    ExecStart=/opt/basalt-ada/bin/basalt serve --config /root/skynet-lab/b15d-operational.json --max-running 2 --health-loading 503
Rollback (when idle): remove only this drop-in, systemctl daemon-reload, systemctl restart skynet-inference.service. No model download or other parameter changed. Keep 2 slots provisionally; defer further concurrency tuning (resource snapshot, long contexts, 4+ slots, repeated trials, real-client latency, auxiliary/compaction optimization) to Skynet workstream.

## Next steps
OPO01-M Computer Use: safe graphical local Windows test, verify tool/backend and approvals; no personal files or external actions.
OPO01-N routines: native scheduling, harmless local test, verify execution and remove test routine.
OPO01-O delegation/Kanban optional, defer unless practical need.
OPO01-P local voice optional/deferred; STT/TTS providers not verified local.
OPO01-Q mandatory privacy/security review: network/external fallback, permissions, destructive action confirmation, private profile handling, no unapproved installs, stability, verify SOUL/profile and configuration. No production or zero-cloud guarantee yet.
OPO02 real study workflow after acceptance. Exam early April 2027; personal assistant not limited to exam. No changes to stable QMD corpus, no new custom implementation.
