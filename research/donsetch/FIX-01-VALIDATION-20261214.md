# FIX-01 validation — 2026-12-14

Upstream baseline 399f06a (5.7.14), CT259 /opt/donsetch-dev. Baseline binary SHA256 066918b1abd4d960515694b4dff0cbf41bcc865c098da34bf282042887674aa2; preserved under /opt/donsetch-tests/FIX-01-04-20261214-142455/donsetch-baseline. Baseline live probe on Oracle 19c Reference PDF returned no_match for RSSIZE/XACTS after 500 pages; 2.21s, RSS123004KiB, exit0. Last-Modified Wed, 30 Sep 2026 17:25:16 GMT.

Local branch fix/pdf-page-limit; working-tree patch applied, not yet committed in upstream clone. Five files changed (49 insertions, 3 deletions): config.rs field/default500/range1..10000/field schema; CLI settings schema control and get/set; pdf/mod.rs passes configured limit to parse_with; extract/mod.rs propagates existing PartialContent when pages_meta.len()<page_count (reason PDF page limit, items_found/read, items_total/total); docs/setup.md. cargo fmt and git diff --check pass. Build dist-thin --locked --features ocr,http pass 1m04s, peak2.3G, CPU3m17.044s. Modified binary SHA256 72144ec8b00f747ff8b7e916614bf8b4b1ce1c97560f3f69a0ac4335fd93c588. Settings get confirms default500, env DONSETCH_FETCH__PDF_MAX_PAGES.

Live results /opt/donsetch-tests/FIX-01-08-20261214-143006, isolated cache per case, same URL https://docs.oracle.com/en/database/oracle/oracle-database/19/refrn/database-reference.pdf, all exit0:
- P01 limit500 RSSIZE/XACTS: unverified 0/2, partial true, reason PDF page limit, items_found500 items_total2487, 2.16s RSS124184KiB.
- P02 limit3000 RSSIZE: match 1/1 section s5713 exact NUMBER bytes description, pages2487, 5.09s RSS237240KiB.
- P03 limit3000 XACTS: match 1/1 section s5713 exact NUMBER active transactions, pages2487, 5.12s RSS237840KiB.
- P04 limit3000 SKYNET_NONEXISTENT_COLUMN_984731: no_match 0/1 pages2487, 5.01s RSS237596KiB.
All probes content_complete:false by view semantics; absence of partial marker is not a guarantee of perfect extraction. Page-cap regression demonstrated fixed; OCR omissions not solved by this patch. Pending native regression tests/config validation, shared-cache behavior across cap changes, potential metadata clarity improvements, local commit, authenticated fork and upstream PR. gh not authenticated in CT259. No production installation changes. Proposed 10000 upper cap provisional; not stress tested.
