# Hound / DonSeTch — primary evaluation closure, 2026-12-14

Decision: accept DonSeTch v5.7.13 as Skynet's web research engine, native Hermes plugin CT251, Chromium CDP loopback and Bladebro. No custom agent/router or upstream source changes. Keep Forage and classic Hound intact pending separate retirement decision. Primary evaluation closed; this is not unconditional production acceptance or claim all tools fully tested.

## H06-E final evidence
CT251 /root/donsetch-tests/H06-E-20261214-132934/trace.jsonl. Native Hermes/Basalt configuration as H06-A/B/D. Exit0, 347642ms, input210513 output20673 total231186 cache_read180318. 14 calls: 1 describe, 3 search, 10 fetch. Tool-result durations sum149124ms, remainder198518ms inference/orchestration etc. Cumulative usage not simultaneous context. Autonomous query_variants demonstrated; initial variants partly failed, model recovered. SAP old URL redirected to explicitly versioned 7.02.22; modern ABAP Platform and intermediate versions fetched, automatic browser rendering observed. Two SAP notes blocked by authentication, acknowledged in final. Some SAP portal generic navigation shells returned ok:true/content_complete:true, model sought alternate routes. Final identifies documented reserve 2 versus 5 and conflicting legacy summary (10), but entire technical answer not independently validated; exact S/4HANA release mapping and ancillary claims remain model evaluation work. No crawl call. No admin calls observed. Raw trace not committed.
## Decision evidence
H01-H04 checkpoint 7b548f8; H05 plugin eaa14fe, hashes/schema 9a53c9f, Bladebro debeed0; CDP service 1ff4776, screenshot validation e14bcda; H06-A c09c2af, B b432294, D f828442. H04 official full benchmark 220 rows, hit@5 .85, all nine generalist engines returned hits at least once. H06 autonomous search, focus, parallel fetch, missing-column correction, reformulation, PDF section navigation, version contrast demonstrated. Model rigor and efficiency partial, not Hound defects.
## Follow-up backlog (not completed)
- FIX-01A configurable PDF page cap (current constant500); preserve sensible default and resource bounds.
- FIX-01B incorrect no_match on unread truncated PDF; unverified and explicit total/read page metadata.
- FIX-02 search cache key ignores changed engine configuration; verify intended semantics upstream.
- Additional observed issue: SAP portal generic shell may report complete content; reproduce before classifying defect.
- Check upstream current main/issues/PRs before proposing changes. Reproduce minimal cases, submit upstream fixes/tests rather than maintain permanent fork. No issue or PR filed yet.
- Full crawl validation; actual Hermes screenshot image delivery and model vision (current Basalt endpoint text-only); long saturation/recovery; local+web combined research; model evidentiary discipline, latency, reasoning effort. Deferred, not silently passed.
- Resume QMD/local knowledge after targeted upstream PDF work or in separate phase. No repetition of primary Hound benchmark required unless materially changed version/configuration.
