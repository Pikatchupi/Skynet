# H05 — Hermes native DonSeTch integration, 2026-12-14

Continuation of research/HOUND-DONSETCH-CHECKPOINT-20261214.md (7b548f8). H05-C/D executed, native activation and handshake PASS. Live calls from Qwen not yet validated.

CT251: native plugin git pinned@a4bad421, version 5.7.13, binary /opt/donsetch/v5.7.13/donsetch reports 5.7.13, x86_64-unknown-linux-gnu, chrome-156 detected, http/ocr features, static PDFium chromium/7809, git a4bad42. Source/destination hashes not present in latest pasted output, not independently verified here. H05-C END shown. Configuration persisted in Hermes config.yaml:
- plugins.entries.donsetch.settings.binary_path: /opt/donsetch/v5.7.13/donsetch
- auto_install: false
- auto_update: false
- replace_builtin_web: false
- seed_starter_skill: true
- request_timeout_s: 120

hermes plugins enable donsetch succeeded; gateway reload reports gateway_commands active, tools deferred until next session. Existing external plugins google, hermes-mobile-app-connector, hermes-verifier, qqbot, weixin remain enabled. No manual restart performed. hermes donsetch status reports builtin web kept enabled, daemon idle lazy start, native tools donsetch_search/fetch/crawl/screenshot. hermes donsetch test OK 8ms, server tools web_fetch/search/crawl/screenshot. Handshake is not a live web fetch or proof model sees tools.

Skill /root/.hermes/skills/donsetch/SKILL.md is an empty starter, not research guidance. Description: optional personal workflow; asks user once whether to customize or continue without skill. Native tool definitions document parameters. No custom domain rules. For baseline H06 explicitly decline customization/continue without skill; preserve original template as evidence before any removal, no need to change skill until agreed. Evaluate custom guidance separately only if useful.

Next H05-E: verify full binary component hashes against CT259, inspect native schemas via donsetch tools, check Chromium/doctor and live agent session tools/model. No full benchmark repetition. H06: actual model identity and tool traces; autonomous search/fetch/reformulation, source/version checks, abstention and stopping. Preserve existing toolsets and isolate attribution to DonSeTch by inspecting traces. H04-F and upstream PDF/cache fixes remain pending. No new custom connector, no modifications to CT259. Original benchmark artifacts still on CT259; Git contains summaries, not raw JSON.
