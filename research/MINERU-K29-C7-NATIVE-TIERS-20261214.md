# K29-C7 — native tier comparison

CT255 MinerU 4.4.6, original Oracle Database Reference E96196-45 physical page 2271, OCR txt, CPU. Output `/opt/haystack/experiments/qmd-structure/k24-converters/k29c7-20261214-214049`; all three new conversions completed; advanced JSON reused from K29-C3.

| Tier | See Also (both) | Quoted V$UNDOSTAT | Genuine 9.114 V$TEMPUNDOSTAT | Wall s | RSS KiB |
|---|---|---|---|---:|---:|
| flash | text bold | text underline | doc_title level1 | 1.38 | 157636 |
| basic | text bold | text underline | paragraph_title level2 | 2.59 | 713556 |
| standard | text bold | text underline | paragraph_title level2 | 3.36 | 2339892 |
| advanced (C3) | paragraph_title level2 | paragraph_title level2 | paragraph_title level2 | 101.56 | 2810420 |

Reference bbox basic/standard [0.268,0.881,0.394,0.900]; advanced [0.269,0.882,0.393,0.898]. All retain reference text. Standard loads VLM but log shows no explicit VLM inference for this page. Native small-layout path gives correct final classification for this example. Raw layout/VLM predictions and exact classification origin not yet directly confirmed. Flash genuine title classified differently; do not conclude corpus-wide correctness or switch tiers. Advanced table gains must be preserved.

Next K29-C8: inspect installed native CLI/config and high/xhigh orchestration for documented separation of layout/text classification from table VLM; identify existing native debug/raw model output and whether layout predictions are available to advanced title normalization. Read-only inspection before any patch, no new model, no GPU, no repeat advanced until necessary. If no supported option, isolate exact upstream defect with both raw model predictions; any temporary upstream candidate must test genuine titles, conflicting predictions, tables, and non-Oracle pages. Do not patch QMD to hide conversion error. No deployment changes.
