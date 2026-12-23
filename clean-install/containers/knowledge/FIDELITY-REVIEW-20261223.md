# KNOWLEDGE08 - Fidelity review
Date: 2026-12-23

## MAP03 acceptance

Henry autonomously selected the ingestion skill,
used native SSH access, inspected 44 F2 reports
and verified the four original PDF hashes.

Five failed table merge operations were reviewed
against the original PDFs.

All five boundaries contain independent rows.
The conservative fallback preserved their content.

## Approved artifact selection

| Source SHA prefix | PDF pages reviewed | Artifact |
|---|---|---|
| 65832e1c3ad4 | 858-859 | merged.md |
| 788ba11a83a9 | 1005-1007 | enhanced.md |
| a31b1bca8f09 | 420-421 | enhanced.md |
| d15f39405247 | 418-419 | enhanced.md |

Human approval: 2026-12-23.

Preserve original REVIEW reports and evidence.
No F2 rerun or native code modification required.

PostgreSQL uses merged.md because two title
leveling operations failed.

The other 15 title-only REVIEW documents retain
the previously selected merged.md fallback.

## Agent acceptance

MAP03: PASS with observations.
Native access and original PDF access validated.

Future improvements:
- Tool iteration efficiency and context consumption.
- Verify current index state before reporting it.

Henry's statement that CT270 lacks a qmd directory
was incorrect. The isolated pilot index exists.

## Index promotion

Artifact selection approved.
Historical state at time of review: corpus update, embedding completion, retrieval
validation and production promotion were pending. These passed later that day; see [KNOWLEDGE09 acceptance](ACCEPTANCE-20261223.md). Do not repeat this fidelity review without new evidence.
