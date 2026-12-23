---
name: skynet-ingestion
description: Use when ingesting technical docs in Skynet. Convert/audit/postprocess via existing CT255 tools.
---

# Skynet — Ingestión documental autónoma (LAB/POC)

Proyecto Skynet: ingestión de documentación técnica pública. Entorno LAB/POC. Hermes es el orquestador Y el evaluador de calidad documental: decide con evidencia, sin aprobación por documento. No desarrollar motores de conversión/ingestión nuevos ni sistemas de gestión de tareas; orquestación mínima sobre herramientas existentes. No modificar servicios operativos de Skynet (Basalt CT250, QMD operativo); si se necesitan recursos, informar.

## Acceso

- CT255 "haystack" (Proxmox prxsky1): `ssh -i ~/.ssh/skynet-ingestion_ed25519 -o BatchMode=yes root@192.168.0.170 '<cmd>'`. Único puerto abierto: 22. No hay exec por API PVE ni guest agent.
- Repo Pikatchupi/Skynet (GitHub privado): clon en CT255:/opt/skynet-repo. Leer docs sin tocar working tree: `git fetch origin main && git show origin/main:<path>`. Runbook maestro: `research/SKY-KNOWLEDGE01-C05-POSTPROCESS-CLOSE-RUNBOOK-20261216.md`.
- LLM posproceso: qwen4-base en `http://192.168.0.164:8134/v1` (CT250 Basalt; NO usar el endpoint remoto por defecto de MinerU). Health antes de campaña: `curl -s http://192.168.0.164:8134/v1/models` desde CT255.
- GPU RTX4060Ti en CT255 compartida con Basalt: conversiones (fase 1) usan GPU; NO lanzar conversión si Basalt tiene carga GPU. Posproceso (fase 2) NO usa la GPU del CT255 (LLM remoto) → seguro reutilizar conversiones existentes.

## Rutas (BASE)

`BASE=/opt/haystack/experiments/qmd-structure/k24-converters`, Python del venv MinerU: `$BASE/mineru/bin/python`.

- Fase 1 (conversión): `c04g-volume-20261216-155429/` — `run.sh` (batch PDF→ZIP con mineru-kit), `documents.txt`, `mineru-config.yaml` (backend ONNX), `outputs/<doc>.zip`, `results.tsv` (doc/páginas/RC/segundos/bytes/estado CONVERTED|INVALID_ZIP|FAILED), `logs/`, `audit-volume.py`, `audit-<ts>/`, `latest-audit`.
- Fase 2 (posproceso nativo): `c05b-volume-*` (merge celdas), `c05c-title-pilot-*` (piloto títulos), `c05d-final-20261216-203614/` (campaña final: por doc `baseline.md`, `merged.md`, `enhanced.md`, `enhanced.json`, `report.json`; `summary.json`, `postprocess.log`).
- Biblioteca de PDFs originales: `/opt/haystack/library`.
- Corpus HTML oficial espejado (R05): CT255 `/opt/haystack/html-corpus/mirror-20261216/` (95 archivos: 41 contenido + 54 assets; `SHA256SUMS-mirror-20261216.txt` en el padre).
- Evidencia persistente R04: CT251 `/root/skynet-evidence/hermes-ingestion-04-20261216/` y CT255 `k24-converters/r05-consolidation-20261216-2300/evidence/` (17 archivos, hashes verificados).

## Fase 1 — conversión y auditoría (herramientas existentes)

- `run.sh <lista>` convierte cada PDF con `mineru-kit parse --tier advanced --ocr-mode txt --format zip`, valida RC+ZIP+integridad, registra en results.tsv. OJO: deriva RUN de su propio directorio, sobreescribe outputs/results.tsv por documento — para campañas nuevas usar directorio/run propio o reutilizar ZIPs existentes.
- `audit-volume.py <run_dir>`: cobertura (middle_json/structured_content con las N páginas esperadas), recall de texto vs `pdftotext -layout`, identificadores técnicos, tablas, evidencia de peores páginas. Salida `audit-<ts>/` con 01..08 JSON + `09-summary.tsv` (document, pages, seconds, warnings, dropped_blocks, tables, headings, code, evaluable_pages, below_95/90/80/50) y `02-summary.json` (incluye counts de listas). Heurísticos = candidatos, no errores; no hay umbral numérico universal de rechazo.

## Fase 2 — posproceso nativo MinerU (receta C05, interfaces version-pinned)
Runbook maestro del repo: research/SKY-KNOWLEDGE01-INGESTION-PROCEDURE-R05-20261216.md (procedimiento end-to-end recepción→admisión/cuarentena consolidado en R05).

En el venv MinerU, en el MISMO objeto en memoria: `cells=True/titles=False` → reportar → luego `titles=True/cells=False` → reportar. Interfaces (verificar firmas con inspect antes de assumptions):

```python
from docvortex.schema import MiddleJson  # MiddleJson.from_dict(json.loads(...)) requiere full_document para title leveling
from mineru.config import LLMAidedConfig, LLMAidedFeaturesConfig
from mineru.backend.postprocess.llm_aided import apply_llm_aided_postprocess, LLMAidedReport
from mineru.render.markdown import render_markdown
```

Config LLM obligatoria: `api_key="***", base_url="http://192.168.0.164:8134/v1", model="qwen4-base", enable_thinking=False, max_concurrency=1`. Temperature nativas: cells 0.1, titles 0.7; no patchear prompts. Serializar SIEMPRE `obj.to_dict(skip_defaults=True)` y recargar con `MiddleJson.from_dict` (roundtrip). Con skip_defaults=False fallan validaciones continues_prev (57 errores en C05C) → enhanced.json de C05B NO es recargable; usar solo su Markdown.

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

## Pitfalls

- postprocess.log de campaña = 5-7 MB: parsear selectivamente (grep/tail/summary.json), nunca volcar a contexto.
- No releer ZIPs gigantes enteros; extraer miembros concretos (middle_json.json, structured_content.json).
- C05D: fallos de títulos conocidos en oracle-db_19c_performance-tuning (2/16) y postgresql (6/150) — causa: niveles 7/8 no válidos + key34 ausente, finish_reason stop (no truncación).
- Markdown solo no establece citas de página; el corpus QMD necesita page provenance explícito antes de producción.
- Corpus experimental admitido (runbook C05): 8 docs/6552 págs; cuarentena: soa-wlst-reference (183p), data-guard (336p). PostgreSQL: preferir enhanced.md de C05B (hunk setval) sobre C05D.
- "No more conversion/postprocess runs before QMD benchmark" era restricción del cierre C05; el usuario puede autorizar pruebas explícitas — registrar siempre la autorización.
- Decisiones LLM individuales no deterministas; el workflow completo debe ser reproducible, no cada llamada.
- `wget -x -P <dir>` incluye el hostname en la ruta local (`<dir>/docs.oracle.com/...`); los scripts de parseo de assets deben usar esa ruta completa.
- Referencias absolutas `/sp_common/...` de páginas OHC solo resuelven si se sirve el mirror con docs.oracle.com como raíz; las relativas `../../dcommon/...` de docs 11g resuelven nativo.
- Evidencia de R04 estaba en scratch de CT251 (poda 24 h): preservar SIEMPRE en /root/skynet-evidence/ (CT251) + evidencia en CT255 con SHA256SUMS verificados.
- Instalación limpia: el parche C05 de title_leveling.py (SHA256 65321bd0...) NO se lleva a instalaciones limpias; el original restaurado verificado es 09ba367f... (checkpoint R04). Checklist en research/SKY-KNOWLEDGE01-CLEAN-INSTALL-R05-20261216.md del repo.
