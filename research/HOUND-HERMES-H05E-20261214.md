# H05-E — technical verification 2026-12-14

Continuation eaa14fe. H05-E completed with blocker; do not mark whole integration ready. CT251 and CT259 SHA256 match for all three files:
- donsetch f280da6104417792f36837c3b638be6383e0fbbaabc06e8c83f6f043c8bb742f
- bladebro f01a4f9b987f53b8c4a92e129fadd626b01bc1b16edb79d324f0a1ba83ba9a6a
- libonnxruntime.so ffc84d48e845cf0b562ba4ea5ca32aaafc0d4069019fef4f63095b307d0270ad

Chromium 156.0.8078.149 Debian13. Doctor 24/29 passed, 3 warnings, 2 failures. Browser launch root without --no-sandbox unsupported; DevTools never opens. Tier2 bladebro detected 2 cold lanes, not yet live verified in CT251. PDFium static, ONNX AVX present. example.com reset repeats CT259 known probe issue; other domains not yet tested on CT251. OCR models not cached, optional BrightData/unlocker absent. Default config, fresh cache92KB, direct egress, no proxies, no SearXNG. Do not disable Chromium sandbox or change LXC isolation indiscriminately; inspect native browser options and compare actual root vs nonroot runtime before deciding. H05-F pending.

Native MCP schemas from donsetch tools:
- web_search query required; query_variants max2, lang explicit selects language-aware local sources (configured providers bypassed), max_results default7 max12, deadline_ms500–600000, read max3, intent auto/web/code/paper/news/entity/image, contact_sheet. Description says snippets support only stated content, fetch full text, cite meta URL.
- web_fetch url required string or array max12; must_contain max8 with match/partial/no_match/unverified, focus, toc, section, offset, max_chars default16000/batch48000, links bool/urls/handles, since_last, image_text first4, transcript, tier2 auto/force/off, replay_contract auto/off, lang, deadline_ms500–600000 per URL. Description says unresolved ok:false/content_ok:false/thin:true; follow next_action and use cheapest view first.
- web_crawl mode full/map/plan/run/get/diff/sites/forget, focus, explain, refresh, handle/job/section/offset, max_pages default10 cap200, map_limit default120 max50000, max_depth2, max_total_chars60000 cap500000, per_page_max8000 cap40000, include/exclude paths, same_host true, respect_robots true, deadline_s120 cap600, since_last, dataset, resume. Cite page URLs.
- web_screenshot url required, full_page, wait_ms max5000, deadline_ms default60000. Inline PNG, private/loopback blocked.
Schemas native binary verified, actual Hermes-exposed model schema still to verify. No custom skill needed for parameter explanations.

Hermes CLI help confirms -t toolsets, -m model, --provider, --reasoning, --ignore-rules (skips memory/rules/preloaded skills), --usage-file with -z. CAUTION: -z auto-bypasses approvals; use interactive session or restricted toolset for research, no shell tools required. --safe-mode disables plugins, not appropriate. Need inspect native tool listing and actual model config (do not dump secrets) before H06. No H06 executed.
