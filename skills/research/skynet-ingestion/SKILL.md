---
name: skynet-ingestion
description: Inspect, audit and manage SKYNET technical document ingestion, fidelity review and corpus admission using existing native tools.
---

# SKYNET - Document ingestion

## Required entry point

Before any ingestion task, read the current repository instructions and the
authoritative production runbook:

    cd ~/skynet-repo
    cat AGENTS.md
    cat clean-install/containers/knowledge/INGESTION-MASTER.md

Read the relevant current checkpoint in PROJECTS.md, CURRENT_STATE.md and
ROADMAP.md, including the dated fidelity approval. For details follow the
runbook's links rather than replaying research. Check the current commit
and runtime evidence before selecting an action. This skill is a pointer,
not a separate copy of the pipeline.

## Environment and operational rules

- Production Knowledge is CT270: use existing `ssh skynet-knowledge` from
  the agent terminal (infrastructure identity henry). The historical CT255
  and CT259 paths are LAB evidence only. Do not invent credentials or tools.
- Native programs: /opt/skynet/knowledge; Python /opt/skynet/mineru/bin/python.
  Data: /var/lib/skynet/knowledge. Catalogue: intake/catalog.json.
  Originals: /srv/skynet/library/Biblioteca/<catalog destination>;
  catalogue staging is an absolute local path. Verify SHA256.
- Inspect actual receipts, audits, attempts, selection, index and running
  jobs; resume from the first missing stage. Do not repeat valid work.
- F1 MinerU Advanced GPU, structural audit, F2 native cells then titles on
  local Basalt, fidelity/selection, QMD native preparation/update/embedding,
  retrieval acceptance, controlled promotion. Exact interfaces, gates and
  GPU recipe are in INGESTION-MASTER.md. No replacement engines.
- Native QMD GPU batch uses K31 Vulkan P1; normal retrieval CPU P2. Do not
  repeat K31 or use the old TEI benchmark as the native embedding recipe.
- Read-only scope: inspect and report, no production mutation. Follow
  ACCESS-POLICY.md; privileged writes, GPU windows and promotion require
  authorized mechanism and explicit approval. Do not grant yourself rights.
- MAP03 verified read-only SSH access and four original PDF hashes. Do not
  infer all files or privileged actions are accessible; test required scope.
- For fidelity, inspect targeted failed operations and original physical
  PDF pages, preserve report/assessment and record decisions separately.
  Title-only failure: evaluate merged; failed merge: compare original and
  select only with evidence. Never infer missing text or equate F2 OK with
  semantic certification.
- SOA WLST E96877-03 and Data Guard E41134-03 use approved R05 HTML; never
  index their rejected PDF Markdown or invent page references for HTML.
- QMD MCP is retrieval; ingestion administration uses native scripts/CLI
  under authorized identity. Preserve model, sources, accepted artifacts and
  prior index; verify body hashes, no pending vectors, retrieval and rollback.
- INGESTION-AUTO01 remains pending end-to-end acceptance. Do not claim that
  a generic autonomous executor, HTML adapter, exception-aware incremental
  update or automatic promotion is already implemented. Follow the runbook
  gap list rather than improvise substitutes.

Original POC skill: HISTORICAL-POC.md. Prior detailed decisions and native
interfaces remain referenced from the master runbook.
