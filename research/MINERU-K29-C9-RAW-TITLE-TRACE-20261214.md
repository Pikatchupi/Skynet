# K29-C9 — raw title conflict confirmed

CT255 MinerU4.4.6 CPU ONNX and llama.cpp, OCR txt, physical2271 Oracle E96196-45. `/opt/haystack/experiments/qmd-structure/k24-converters/k29c9-20261214-214431`: 00-window-before.json, 01-title-split-before.json, 02-title-split-after.json, advanced.json, config-options.txt. Trace successful, VLM two-step97.44s, model-list98.526s, parsed1. Before normalization VLM already emits five `title` blocks with null content; after `_apply_layout_title_split` all five paragraph_title level2. Layout already predicts four text and one authentic paragraph_title. Page 1700x2200, native minimum-area overlap threshold0.8. No code change.

| VLM normalized bbox | Layout index | label | score | min-box overlap (calculated from logged floats) | IoU |
|---|---:|---|---:|---:|---:|
| .243,.083,.350,.099 |3|text|.9137|1.000|.8653|
| .269,.108,.437,.124 |4|text|.9169|1.000|.8666|
| .088,.166,.433,.191 |5|paragraph_title|.9695|1.000|.8993|
| .243,.857,.350,.874 |8|text|.7844|1.000|.9018|
| .269,.882,.393,.898 |9|text|.9036|1.000|.8668|

Raw layout table index7 score.9886. VLM and layout boxes align extremely well; no evidence that grounding geometry caused this failure, despite llama.cpp warning about image min tokens. VLM title classification is wrong; title split consolidates it because only DOC_TITLE matches are considered. No independently configurable layout/table switch identified in CLI/config audit; title_leveling only hierarchy. Verified upstream master normalization.py blob127b129da5f58cbfea3d64a01de67d1c71e12cbf still has same function on 2026-12-14 (https://github.com/opendatalab/MinerU/blob/master/mineru/backend/analysis/pdf/normalization.py). Upstream issue #3776 is older hierarchy/missing-title report, not this specific two-model conflict. No exact duplicate found in limited public search; no issue filed yet.

Next K29-C10: offline replay of captured native data; evaluate narrow structural candidate using native overlap primitives, two-way coverage and unambiguous one-to-one matches. Treat this as a testable hypothesis only, retain genuine titles, unmatched/ambiguous blocks and tables. No score threshold tuned on this page. Add negative controls and subsequent real non-Oracle pages before proposing any upstream change. No inference for replay, no installed source changes, no GPU.
