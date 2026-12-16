# R05 STATE — consolidación y cierre fase 2 (HERMES-INGESTION-05)
- 2026-12-16 23:01 UTC: checkpoint R04 leído (f0d1f12, origin/main).
- 23:03 HITO 1 OK: evidencias R04 preservadas permanentemente.
  CT251: /root/skynet-evidence/hermes-ingestion-04-20261216/ (17 archivos, SHA256SUMS-CT251.txt).
  CT255: /opt/haystack/experiments/qmd-structure/k24-converters/r05-consolidation-20261216-2300/evidence/hermes-ingestion-04-20261216/ (hashes verificados 17/17).
  PDFs oficiales coinciden sha256 con biblioteca (provenance conservada).
- 23:08 HITO 2 OK: corpus HTML completo espejado con wget (herramienta existente).
  CT255 /opt/haystack/html-corpus/mirror-20261216/ = 95 archivos (41 contenido + 54 assets), 0 fallos.
  SHA256SUMS-mirror-20261216.txt (95). Cobertura TOC: SOA 6/6 + DG 33/33; anclajes 614/614 + 400/400.
  Ediciones verificadas localmente (E96877-03/Aug 2019; E41134-03/Feb 2014).
  Controles de defecto 8/8 PASS. Consistencia byte-idéntica con muestras R04.
  MANIFEST-html-corpus-20261216.md persistido (CT255 R05 + CT251 evidence).
  Límite registrado: sin paginación HTML, no se mapea página-PDF↔HTML (para QMD).
