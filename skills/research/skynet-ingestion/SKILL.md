---
name: skynet-ingestion
description: Inspect, audit and manage SKYNET technical document ingestion, fidelity review and corpus admission using existing native tools.
---

# SKYNET - Document ingestion

## Environment and access

Production ingestion runs on CT270 skynet-knowledge.
Use the configured SSH identity directly:

    ssh skynet-knowledge '<command>'

Authentication, aliases and pinned host keys are configured.
Do not create credentials or substitute access mechanisms.
Use the local terminal for SSH.
CT255 Haystack is historical and must not be used for production ingestion.

The authoritative repository is ~/skynet-repo.
Read AGENTS.md and relevant project documentation first.

## Production paths

On skynet-knowledge:

- Programs: /opt/skynet/knowledge
- MinerU Python: /opt/skynet/mineru/bin/python
- Data: /var/lib/skynet/knowledge
- Intake catalog: intake/catalog.json under the data directory
- Conversion receipts and artifacts: conversions/<source_sha256>/
- Structural audit evidence: audits/
- F2 attempts: postprocess/<source_sha256>/attempt-*/
- QMD data: qmd/
- Original document library: /srv/skynet/library

Read-only access to intake, conversions, audits and postprocess
has been validated through SSH.
Original PDF access remains pending validation.
Do not assume catalog destination paths are absolute.
Resolve source paths using the catalog and native conversion code.

## Native programs

Inspect existing program interfaces before execution:

- convert.py: F1 conversion
- audit.py and audit-volume.py: structural audits
- postprocess.py and postprocess_doc.py: F2 processing
- prepare-qmd.py: corpus preparation

Do not develop replacement conversion, auditing or indexing engines.

## Inference and GPU

LLM endpoint:
http://skynet-inference.pika.com.es:8134/v1

Model: qwen4-base.
F1 conversion requires controlled GPU allocation.
F2 uses remote inference.
Never change GPU allocation or stop Basalt without authorization.
Never launch a new campaign during a read-only review.

## Fidelity review

Use catalog, receipts, audit summaries and F2 reports.
Inspect specific attempt artifacts:

- baseline.md
- merged.md
- enhanced.md
- merged.json
- enhanced.json
- report.json
- assessment.json
- postprocess.log

Distinguish conversion success, structural validity,
LLM operation success and semantic fidelity.

Identify failed operations using selective log inspection.
Compare affected content against the original PDF.
Use pdftotext and page images where necessary.
Do not infer missing content.
Do not dump complete large logs or ZIP contents into context.

For title-only failures, evaluate the cells-only merged Markdown.
For table merge failures, evaluate baseline Markdown as a
provisional fallback, not as proof of semantic correctness.

## Historical validated procedures

Read these existing repository documents before repeating research:

- research/SKY-KNOWLEDGE01-C05-POSTPROCESS-CLOSE-RUNBOOK-20261216.md
- research/SKY-KNOWLEDGE01-INGESTION-PROCEDURE-R05-20261216.md
- research/SKY-KNOWLEDGE01-CLEAN-INSTALL-R05-20261216.md

The original POC skill is preserved in HISTORICAL-POC.md.
Its historical hosts, paths and credentials are not current
production access instructions.


## Fase 2 — posproceso nativo MinerU (receta C05, interfaces version-pinned)
Runbook maestro del repo: research/SKY-KNOWLEDGE01-INGESTION-PROCEDURE-R05-20261216.md (procedimiento end-to-end recepción→admisión/cuarentena consolidado en R05).

En el venv MinerU, en el MISMO objeto en memoria: `cells=True/titles=False` → reportar → luego `titles=True/cells=False` → reportar. Interfaces (verificar firmas con inspect antes de assumptions):

```python
from docvortex.schema import MiddleJson  # MiddleJson.from_dict(json.loads(...)) requiere full_document para title leveling
from mineru.config import LLMAidedConfig, LLMAidedFeaturesConfig
from mineru.backend.postprocess.llm_aided import apply_llm_aided_postprocess, LLMAidedReport
from mineru.render.markdown import render_markdown
```

Config LLM obligatoria: `configured local inference authentication, base_url="http://skynet-inference.pika.com.es:8134/v1", model="qwen4-base", enable_thinking=False, max_concurrency=1`. Temperature nativas: cells 0.1, titles 0.7; no patchear prompts. Serializar SIEMPRE `obj.to_dict(skip_defaults=True)` y recargar con `MiddleJson.from_dict` (roundtrip). Con skip_defaults=False fallan validaciones continues_prev (57 errores en C05C) → enhanced.json de C05B NO es recargable; usar solo su Markdown.

Verificaciones por documento: roundtrip OK, cambios solo en niveles de encabezado (entre merged/enhanced), hash del PDF original inmutable, diff normalizado vs baseline, contadores headings before/after. Las respuestas LLM válidas NO equivalen a exactitud semántica; la igualdad de render NO equivale a aceptación de schema/fidelidad.

## Gates de admisión (evaluación autónoma)

Objetivos (automatizables): RC0 conversión; ZIP íntegro; cobertura de páginas; roundtrip; hash de origen intacto; diff explicable. Semánticos: investigar contrastando con el original (pdftotext, imagen de página si hace falta), intentar corrección acotada, re-validar. Estados por documento: intake/converted/audited/postprocessed/review/admitted/quarantined/indexed; etapas idempotentes y retomables; aislamiento de fallos por doc; promoción atómica conservando versión aprobada previa. Manifest con: source hash, artifact elegido (hash/path), decisión+razón, provenance, defectos no resueltos.

## Cuarentena y recuperación (política del runbook)

Docs con defectos de fidelidad no resueltos: conservar TODO (original, artefactos, evidencia), reason+status, excluir del corpus. Recuperación ordenada: 1) buscar HTML oficial equivalente (mismo producto/version/edition), validar disponibilidad; 2) si no, UN test acotado de conversion alterno existente; 3) reparación individual asistida por LLM solo si vale la pena. Nunca inferir texto faltante; preservar identificadores/código; re-auditar antes de readmisión. Sin herramientas de reparación genéricas.

## Corpus HTML oficial admitido (R04/R05)

- SOA WLST E96877-03 (183p) y Data Guard E41134-03 (336p): ADMITIDOS vía HTML oficial completo (decisión R04 no reconsiderada). Markdown MinerU de ambos EXCLUIDO del corpus; artefactos de conversión intactos (c04g/c05d).
- Espejo local: estructura de URL replicada (`wget -x -P`), cobertura TOC 6/6+33/33, anclajes del TOC verificados en página destino, controles de defecto 8/8 PASS, ediciones verificadas, byte-identidad con muestras R04. PDFs oficiales sha256 == biblioteca (provenance).
- Límite explícito: el HTML oficial NO es paginado; NO se mapea página-PDF↔HTML y NO se inventan números de página. Citación canónica = URL + anclaje (GUID-i / iXXXX).
- Indexación QMD del corpus HTML pendiente de page provenance explícito (fase siguiente).


## Operational restrictions

Historical corpus admission decisions remain valid evidence,
but production promotion requires current validation.

Reuse the official HTML mirror for SOA WLST E96877-03
and Data Guard E41134-03. Do not admit their rejected
MinerU Markdown or invent PDF page references for HTML.

Preserve original data, evidence and previous approved indexes.
Production changes require explicit human authorization.
For read-only reviews, report evidence and recommendations only.

Use QMD MCP for retrieval, not ingestion administration.
Do not reconvert, postprocess, reindex or promote without authorization.
