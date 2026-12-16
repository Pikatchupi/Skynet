# SKY-HERMES-CTX128 — checkpoint 2026-12-16

Status: APPLIED. Validation of sustained Hermes compression pending; do not confuse recorded configuration with acceptance. Required input for clean installation.

## Basalt CT250
Service skynet-inference; /root/skynet-lab/b15d-operational.json (version 2).
Model /mnt/modelos/basalt/dflash2-experiments/basalt-final-20261212T104324Z/Qwen4-35B-A3B-UD-Q4_K_XL-v3-DFlash2.basalt; alias qwen4-base; gpu 0; max-context 131072; kv int8.
Engine: expert-profile /opt/basalt-ada/data/profiles/qwen4exp-40x256.prof; resident-experts true; pool-workers 4; ram-reserve-mib 6144; prefill-cpu-share 0.6; spec 8; ple-io ram; vram-reserve-mib 1024; drafter dflash2. Server host 0.0.0.0 port 8134. Keep network restricted to trusted clients; no credentials in repo.
Systemd override /etc/systemd/system/skynet-inference.service.d/90-lab-concurrency.conf:
```ini
[Service]
ExecStart=
ExecStart=/opt/basalt-ada/bin/basalt serve --config /root/skynet-lab/b15d-operational.json --max-running 8 --health-loading 503
```
CT250 12 cores, 96 GiB RAM, 4 GiB swap. Default KV pool on. Startup confirmed 8 slots up to 131072 each, shared ceiling 903680 cells (not eight fully populated 128K contexts), 60 GiB RAM available, no swap. Single-slot 128K startup also passed. Direct API test: 75055 prompt tokens, 42 generated, correct beginning sentinel SKYNET-128K-7429, 18.73s total, prefill 4175.5 t/s, decode 139.3 t/s. Full simultaneous long-context load not yet validated. No change to model or DFlash2.

## Hermes CT251
Hermes v1.0.5 stable e84079c39520, git install /root/.hermes/hermes-agent, managed Python 3.14.9, OpenAI SDK 2.54.0.
Default profile /root/.hermes/config.yaml; apply via native hermes config set:
```sh
hermes config set model.context_length 131072
hermes config set compression.threshold_tokens 81920
hermes config set compression.target_ratio 0.20
hermes config set compression.protect_last_n 8
hermes config set compression.max_attempts 5
hermes config set compression.proactive_prune_tokens 65536
hermes config set compression.proactive_prune_min_result_chars 8000
hermes config set compression.proactive_prune_min_reclaim_tokens 4096
hermes config set tool_budget.mcp_result_size_chars 20000
hermes config set auxiliary.compression.reasoning_effort low
```
Existing settings: compression.enabled true; threshold 0.5 (absolute threshold interaction to verify); protect_first_n 3; min_tail_user_messages 1; tail_mode lean; prepare_ahead true; micro_compact false; checkpoint_required false; abort_on_summary_failure true; in_place true; auxiliary.compression.provider main; timeout 120. MCP budget CLI warns unknown key, but installed tools/results.py explicitly reads tool_budget.mcp_result_size_chars; effective runtime value not independently tested. read_file and skill_view are pinned/exempt from per-result limit. No auxiliary model deployed.
New CLI session confirmed 14.7K/131.1K pinned after simple OK. Earlier 64K sessions failed despite 32K compression/24K pruning; current 128K session compressed at 33.2K under previous thresholds and continued. New 80K/64K/low values saved and verified, not assumed live in current session. Verify actual threshold and reasoning support in new session. Backups config.yaml.bak-ctx04-*, bak-128k-*, bak-comp128-*, bak-comp-low-*; Basalt /root/skynet-lab/backup-ctx128-* and override backup.
 
## Ingestion continuity
Phase 2 remains open. Solaris P01 58 pages, cells 2/2 titles 7/7, report and manifest present. Oracle Performance P02 380 pages, cells 3/3 titles 16/16 after Hermes modified installed title_leveling.py; semantic acceptance pending. Preserve experimental artifacts, restore original installed file and UV hardlink cache (verify restoration, not yet confirmed here). Do not carry patch into clean installation. Skill skynet-ingestion visible in CLI (53 skills), manually installed after native approval failed description length; normalize and validate final skill via native mechanism. SSH CT251 to CT255 dedicated key; provision fresh key, never commit secrets.
Paths under /opt/haystack/experiments/qmd-structure/k24-converters: p01-solaris-ts-20261216-213344, p02-oracle19c-pt-20261217-0001. Continue current Oracle semantic assessment without rerunning completed tasks. Next resolve SOA WLST Reference and Oracle Data Guard quarantine; then QMD benchmark and RAG validation. Do not index production QMD yet. Earlier campaign close runbook research/SKY-KNOWLEDGE01-C05-POSTPROCESS-CLOSE-RUNBOOK-20261216.md is historical, not process acceptance.
 
## Acceptance to mark later
Confirm new-session compression threshold, actual summary latency and efficacy, preservation of critical instructions, sustained task completion, no context overflow. Record final install procedure, exact versions, rollback, skill, validation and secure connectivity. No new models or services unless a real blocker warrants them.
