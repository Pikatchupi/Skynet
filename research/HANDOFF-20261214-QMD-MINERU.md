# Skynet handoff — 2026-12-14 evening

## Rules and direction
Native documented capabilities first; inspect upstream before changing code; no permanent forks, no custom external preprocessing, no Oracle-specific rules, no extra model unless demonstrated necessary. Temporary upstream contributions acceptable. Lab CTs only; clean final deployment later. Preserve B15-D baseline running CT250 port8134; Swift experimental, not winner. CPU diagnostics unless agreed GPU release. Keep Git checkpoints. Never set -e in interactive Proxmox parent shell; use child bash or subshell.

## QMD state
CT259 /opt/qmd-dev upstream335195b branch fix/markdown-passage-matching, source and test changes uncommitted as far as confirmed. Independent copy /opt/qmd-validation owned qmd-test, compiled dist/cli/qmd.js. Node24.24.0 at /opt/qmd-runtime/node-v24.24.0-linux-x64/bin, Bun1.4.5. Shared makePassageScorer in src/store.ts handles quotes and ASCII Markdown escapes in alternate comparison view, used in extractSnippet/hybridQuery/structuredSearch, original text/offsets unchanged. 14 synthetic tests originally 10 fail4 pass; 9 compatibility tests added; all23 pass. Full official unit suite under qmd-test with QMD_FORCE_CPU/QMD_LLAMA_GPU unset: Node1787 pass81 skip79/79 files182.07s, Bun1783 pass89 skip78 files94.33s, zero fails, types/lint/build/diff check PASS. Logs /home/qmd-test/validation/K28-G-20261214-204943. Diff187 insertions24 deletions across two files. No PR yet. Need check exact/raw tie, negation, boundaries, actual hybrid chunk selection before PR. Do not mix ranking redesign into escape fix unnecessarily.

K29 isolated /home/qmd-test/k29-mineru on CT259, 6 untouched MD from CT251 /opt/skynet-qmd-lab-v1/k26-mineru-pilot/library, SHA256 identical, 600 source pages, index3.5MB zero vectors. Both quoted/unquoted ORA-01552 V$ROLLSTAT V$PARAMETER DBA_ROLLBACK_SEGS V$TRANSACTION primary definitions. V$UNDOSTAT both earlier crossref line766 vs genuine977; pg_stat_activity both earlier280 vs genuine1542. V$ROLLSTAT WRITES regression: now heading1609 instead of row1621; rollback segment RSSIZE XACTS still relevant. Negative ORA-99999 no results. V$PARAMETER score0%, document title misleading; separate issues. K29-D heading ranking deferred because MinerU false title. K18 operational pilot untouched. See QMD-K28G-FULL-UNIT-20261214.md (56ff0da), QMD-K29-MINERU-VALIDATION-20261214.md (0180b3b).

## MinerU false heading investigation
CT255 /opt/haystack/experiments/qmd-structure/k24-converters/mineru venv, MinerU4.4.6 DocVortex0.8.9 mineru-vl-utils2.1.0. Original public Oracle PDF /opt/haystack/library/oracle-db_19c_reference_E96196-45.pdf. PyMuPDF available ONLY /opt/haystack/experiments/qmd-structure/venv/bin/python (not /opt/haystack/venv). K25 advanced GPU 600 pages, tables improved vs standard, preserve outputs. K29-C2 confirmed physical2271 label128 See Also quoted V$UNDOSTAT is 10pt LiberationSans hyperlink xref52804 destination physical2278; authentic section 9.126 V$UNDOSTAT on physical2278 label135 21pt LiberationSansNarrow. No matching PDF TOC entry. Markdown false heading L786, genuine977. K29-C3 isolated advanced CPU pages2271,2278 reproduced both paragraph_title level2 in middle_json, before Markdown. Output /opt/haystack/experiments/qmd-structure/k24-converters/k29c3-20261214-211520/page-{2271,2278}.json, config mineru-config.yaml. Wall101.56/69.27s, RC0. False bbox[0.269,0.882,0.393,0.898], true[0.088,0.698,0.359,0.723]. See 7db5dc7,9f4828c.

C5 source audit: normalization.py _apply_layout_title_split processes VLM type title, doc_title overlap>=0.8 -> doc_title level1 else paragraph_title level2. Ignores other layout classes. title_leveling.py auxiliary LLM explicitly assumes all titles valid; only changes levels, not classification. See 473b8e4. C6 source audit window.py _prepare_window_result: high restores native high tables in txt, high/xhigh convert VLM results, xhigh normalizes and applies title split; layout.py _build_vl_style_layout_blocks maps small layout model categories to external VLM blocks for high. snapshots.py native DocVortex lazy text/full snapshot with geometry/links, NOT debug dump; no new dependencies needed to inspect native evidence. Whether small layout model classifies false heading correctly unknown. Do not blindly demote hyperlinks (real headings may contain links), or quoted titles. If both models wrong, prefer upstream issue with minimal reproduction over artificial heuristic.

## NEXT: K29-C7 pending result, not yet confirmed executed
Compare native flash/basic/standard on physical2271 with already existing advanced JSON; no GPU, no repeat advanced. Exact runnable command below.

```bash
pct exec 255 -- bash -s <<'SH'
set -Eeuo pipefail
BENCH=/opt/haystack/experiments/qmd-structure/k24-converters
PDF=/opt/haystack/library/oracle-db_19c_reference_E96196-45.pdf
OUT="$BENCH/k29c7-$(date +%Y%m%d-%H%M%S)"
mkdir -p "$OUT"
cp "$BENCH/k29c3-20261214-211520/page-2271.json" "$OUT/advanced.json"
export MINERU_CONFIG="$BENCH/k29c3-20261214-211520/mineru-config.yaml"
export MINERU_MODEL_ONNX_DEVICE=cpu
for TIER in flash basic standard; do
  echo "===== $TIER ====="
  /usr/bin/time -f 'WALL=%e RSS_KB=%M' "$BENCH/mineru/bin/mineru-kit" parse "$PDF" --pages 2271-2271 --tier "$TIER" --format middle_json --ocr-mode txt --output "$OUT/$TIER.json"
done
python3 - "$OUT" <<'PY'
import json,sys
from pathlib import Path
for f in sorted(Path(sys.argv[1]).glob('*.json')):
    print('\n=====',f.stem,'=====')
    for p in json.loads(f.read_text())['pages']:
        for b in p['blocks']:
            c=json.dumps(b.get('content',''),ensure_ascii=False)
            if 'UNDOSTAT' in c.upper() or 'SEE ALSO' in c.upper():
                print(b.get('type'),b.get('level'),b.get('bbox'),c[:1200])
PY
echo "RESULTADOS: $OUT"
echo '===== FIN K29-C7 ====='
SH
```

## Upstream tracking
DonSeTch PRs https://github.com/dondai44423/donsetch/pull/521 PDF cap and partial result, /522 optional provider cache key. Status not freshly verified. QMD PR in preparation, MinerU issue/PR under investigation. User discussed tracking PR reviews CI merges and first official release containing fixes, pin versions until fixes included or explicitly reapply and test. Proposed adding to existing daily08:00 Radar tecnológico Skynet and central research/UPSTREAM-PATCHES.md; user has not explicitly approved automation change yet. Do not claim automation updated. Existing DonSeTch reproduction roadmap604f7b5. No deployment changes in this phase.

Resume from K29-C7 output, avoid replaying completed tests. Remaining larger roadmap: QMD hybrid+BGE-M3 TEI, provenance and fidelity, Hound Open WebUI integration, vision Hermes/UI, office tools and project folders, clean rebuild after selection.
