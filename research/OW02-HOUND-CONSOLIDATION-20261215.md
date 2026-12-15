# OW02 — Hound consolidation, Open WebUI LAB — 2026-12-15

## Scope and dependencies
OW01 passed according to user handoff. Continue H07-A (2136a51), H07-C (2252a49), H07-D (94bf26b). Open WebUI CT257 192.168.0.166:8080, skynet model; Hound CT259 192.168.0.173:8765. No upgrade, additional dependency, proxy, custom bridge or change to Hermes/Forage/Knowledge.

## OW02-A/B — PASS
User terminal evidence: pinned DonSeTch 5.7.13 a4bad42, /opt/donsetch-lab/v5.7.13/donsetch, features http/ocr, dedicated donsetch user, home /var/lib/donsetch-lab. Old transient FIX01/FIX02 failed units and independent bladebro left untouched. Replaced only foreground MCP with donsetch-mcp.service, systemd active/enabled, Restart=on-failure, native HTTP bind 192.168.0.173:8765, /mcp, timeout300. /etc/donsetch/mcp.env root:root 0600, native DONSETCH_TRANSPORT__TOKEN, PATH preserved. Health OK, unauthenticated initialize HTTP401, authenticated HTTP200 protocol 2025-03-26. Forage service remains active :3672. No reboot test performed. 5.7.14 advertised but not installed.

## OW02-C — PASS functional; PARTIAL evidence discipline
User chat export audited, not committed. Fresh PostgreSQL latest stable question; model skynet with native Hound search/fetch and QMD available, builtin web disabled per test setup. Observed only donsetch_web_search (1.686s) and donsetch_web_fetch (0.385s, two official URLs, focus excerpts 18/38 and 10/874). Wall16.623s, final generation112.6t/s, reasoning172, tools6921 context tokens. No failed calls, QMD or Forage calls. Search returned 2/7, only Keenable answered, degraded true, medium confidence; model did not retry. Final identifies major PG19 and Nov19 2026 from retrieved official text; not independently verified as latest minor release. Most features supported, but confuses first logical replication slot with first subscription; NOT IN anti-join condition on NULLs omitted; download link not separately fetched. No further benchmark required.

## OW02-D — PASS
Fresh chat stack vs queue conceptual question. Export output contains reasoning and message only, zero tool calls; correct LIFO/FIFO with examples and Spanish explanation. Wall6.920s, 103.4t/s, 549 generated tokens, 44 reasoning tokens, tools6921 context tokens present despite no calls. User instructed to keep Hound and QMD enabled, builtin web and old Skynet Knowledge disabled. Runtime config not independently inspected. Raw exports not committed.

## Closure and next
OW02 functional acceptance complete. User explicitly reiterated LAB scope; credential rotation deferred to production (credential exposure occurred; do not reuse for production; no credential stored here). Internal plain HTTP is not TLS; network isolation, permissions, credential rotation and production hardening remain pending. Forage retained, no changes to Hermes. Next phase Open WebUI QMD + MinerU, recover existing K30-D and PDF sanitation decisions before changing anything. No new Hound benchmarks or upgrades. Preserve critical-first rule 131ae62.
