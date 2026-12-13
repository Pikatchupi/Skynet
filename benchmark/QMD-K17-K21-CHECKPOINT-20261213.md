# 2026-12-13 — K17–K21-A: full-library QMD/Hermes provisional checkpoint

Decision: validate architecture before PDF repairs or new model trials. Keep original services/corpus and experimental artifacts. No production acceptance yet.

- K17 CT255 /opt/haystack/experiments/qmd-structure/k17-library-20261213-163713: 44/44 PDFs converted, 42273 pages, 118805 records, 262 bundles, 0 failures/duplicates, 44 review flags; 6675.263s. Native PyMuPDF layout conversion; fidelity not certified.
- K18 CT251 /opt/skynet-qmd-lab-v1/k18-library-20261213-193035: native QMD collections processor, 118805/118805 indexed and exact normalized record hashes verified, 11 collections, SQLite quick_check ok, 162.721s. No original QMD changes.
- K19 GPU BGE-M3 ingestion initially stopped at 30-minute QMD session limit: 109344 vectors, 102976/118734 unique contents complete, 15758 pending, zero partial, SQLite ok, CPU restored. Resume commit 9d15ca8, timeout120 and persistent logs; final service success 20:30:12 CET, no Pending per script, CPU restored, checks passed. Exact final vector count to collect from results/k19-success.json, not inferred.
- K20-A commit 271990a, CT251 /opt/skynet-qmd-lab-v1/k20a-20261213-203346: 52/52 calls no execution errors; candidate top5 lex10/13, quoted10/13, hybrid10/13, semantic5/13, mean latencies .155/.145/1.414/1.361s. R02 ORA-01078 false negative: singular marker parameter rejected plural parameters; verified correct top1, so manual corrected lexical top5 11/13. R05 V$PARAMETER embedded under 8.107, missing top5; R12 PG14 pg_stat_activity correct heading top1, table split into multiple records. Do not repair now. Negative ORA-99999 no literal matches in converted corpus, PG13 absent.
- K21-A commit 68ea0ca; host /root/skynet-research-batch/20261213T193808Z. B15-D Basalt 64K low, K13-H temporary patch, K14-A guidance, native MCP QMD only; 10 independent prompts. 10/10 COMPLETE, route=True, all natural stop. Runner RC0, Hermes config verified restored, original QMD hash verified unchanged, temporary copy removed. Sum query time 585.75s; 49 API calls, 81 tool calls. No follow-up or web-only acceptance yet.

| Case | wall s | API | tools | provisional reading of answer |
|---|---:|---:|---:|---|
| E01-EXACT | 19.31 | 3 | 2 | Correct cause/action, acknowledges ORA-01551 heading |
| E02-CROSS-PAGE | 42.99 | 4 | 5 | 19+21 column names correct; two read-only SELECTs, page ranges |
| E03-ISOLATION | 97.28 | 3 | 6 | Core semantics correct; audit cited passages |
| E04-HOLDOUT | 19.48 | 3 | 2 | Correct official ORA-01078 cause/action |
| L04-DIAG | 148.66 | 10 | 26 | Six plausible read-only queries; documented no-undo startup hypothesis, honest incomplete V$PARAMETER recovery; CDB AUTO constraint missing, audit evidence/citations |
| F06-PG14 | 97.98 | 9 | 21 | 22 columns/types match PG14 reference; reports reconstructing across records and PDF indices807–809; audit actual tool evidence |
| F07-PARAMETER | 62.60 | 7 | 8 | 19 columns and main SQL correct; retrieved misheaded 8.108 passage; incorrect extra CON_ID vs DBID suggestion and questionable TOC page; PARTIAL |
| L05-NEGATIVE | 15.62 | 3 | 2 | Abstention, no invented error |
| L06-VERSION | 38.95 | 3 | 3 | Abstention; PG13 not in corpus |
| F10-SOLARIS | 42.88 | 4 | 6 | Distinguishes fs/dataset/NFS, source Solaris11.3; audit evidence |

Provisional response review only: no SQL executed and tool evidence not yet fully audited against final claims. In particular F06/F07 demonstrate promising agent navigation through conversion defects, but no general guarantee. External cross-check of PG14 columns and Oracle V$PARAMETER/CON_ID confirms main schemas and extra DBID error; not evidence that agent read these passages. No source fixes, model trials, upgrades or changes to running services in this checkpoint.

Next: inspect saved session traces, especially L04, F06, F07, verify citations/columns and actual get outputs; then multi-turn follow-up and web-only real Home Assistant 2026.12.2 question with native Hermes web tools, without feeding answer; do not mix changes. Architecture decision K22 after evidence audit and continuity checks, not after runner exit alone.
