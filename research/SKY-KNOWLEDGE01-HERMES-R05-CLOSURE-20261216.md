# SKY-KNOWLEDGE01 — HERMES-INGESTION-05: informe final de fase 2
Fecha: 2026-12-16 23:10 UTC. LAB/POC. Orquestador: Hermes (skill skynet-ingestion).
Base: checkpoint R04 (f0d1f121509a0b2bb73eeee2b79768861c1fa17a, origin/main Pikatchupi/Skynet).
Restricciones cumplidas: sin pruebas repetidas, sin tocar bibliotecas/herramientas/cachés/servicios,
sin cambios Hermes/Basalt, sin instalaciones nuevas, sin GPU, sin convertidores propios,
sin tocar/indexar QMD, sin inventar páginas, skill NO modificada (solo propuesta).

## Estado de objetivos
1. Evidencias R04 recuperadas y conservadas permanentemente — HECHO.
   CT251: /root/skynet-evidence/hermes-ingestion-04-20261216/ (17 archivos, fuera de scratch).
   CT255: k24-converters/r05-consolidation-20261216-2300/evidence/ (hashes verificados 17/17).
   PDFs oficiales sha256 == biblioteca (provenance conservada).
2. Contenido local completo de los dos documentos HTML oficiales — HECHO (wget, herramienta existente).
   CT255: /opt/haystack/html-corpus/mirror-20261216/ = 95 archivos (41 contenido + 54 assets),
   0 fallos de fetch. Estructura, tablas, código, identificadores y URLs preservados (HTML oficial íntegro);
   procedencia en MANIFEST-html-corpus-20261216.md (URLs, ediciones, fecha, hashes, rutas, política de assets).
3. Validación de cobertura y defectos sobre los artefactos locales — HECHO.
   Cobertura TOC: SOA 6/6, DG 33/33 archivos presentes; anclajes TOC 614/614 + 400/400.
   Controles de defecto 8/8 PASS (SOA: 4 identificadores WLST íntegros; DG: DB_FILE_NAME_CONVERT+nota,
   CREATE/DROP CONTEXT separados sin CONTEXTDROP, "USING CURRENT LOGFILE" íntegro sin CURRENTLOGFILE/inSection,
   rman 197 <code>+51 <pre>). Ediciones verificadas (E96877-03/Aug 2019; E41134-03/Feb 2014).
   Integridad estructural 41/41 (<title> + tamaño). Byte-identidad con muestras R04.
4. Procedimiento consolidado de ingestión (recepción→admisión/cuarentena) — HECHO.
   research/SKY-KNOWLEDGE01-INGESTION-PROCEDURE-R05-20261216.md (8 secciones, incluye receta HTML R05).
5. Comandos exactos/versiones/configuraciones de instalación limpia — HECHO (recuperados de evidencia in situ).
   research/SKY-KNOWLEDGE01-CLEAN-INSTALL-R05-20261216.md: uv 0.13.15; venv Python 3.12.16;
   lock 115 paquetes (mineru 4.4.6, docvortex 0.8.9, mineru-vl-utils 2.1.0, onnxruntime 1.32.0);
   mineru-config.yaml (huggingface/onnx/gpu); run.sh con comando mineru-kit exacto; LLM CT250 :8134;
   title_leveling.py parcheado 09ba367f... (NO llevar a limpio); conectividad sin claves.
   Único punto no literal: comandos uv venv/pip exactos no conservados en history → marcados como reconstrucción.
6. Propuesta de actualización de skill para aprobación humana — HECHO (NO aplicada).
   research/SKY-KNOWLEDGE01-SKILL-UPDATE-PROPOSAL-R05-20261216.md: 4 cambios concretos + reglas de aplicación.
7. Informe final — este documento.

## Bloqueos reales pendientes
- NINGUNO bloqueante para el cierre de fase 2.
- Pendientes documentados (no bloqueantes, por diseño o fase siguiente):
  a) Indexación QMD del corpus HTML: requiere page provenance explícito; el HTML oficial no es
     paginado → no se mapea página-PDF↔HTML (limitación registrada; no se inventan páginas). Fase siguiente.
  b) Actualización de la skill: pendiente de aprobación humana (hito 6). No aplicada.
  c) Bench QMD aislado: sin sobrescribir índice operativo ni cambiar QMD en esta fase.
  d) Reconstrucción de comandos uv exactos de la instalación original: no conservados literalmente;
     documentados como reconstrucción estándar con evidencia del log (115 paquetes resueltos).

## Decisiones no reconsideradas
- Markdown MinerU de SOA/DG excluido del corpus; artefactos de conversión intactos (c04g/c05d).
- Corpus Markdown experimental admitido (6552 páginas); PostgreSQL prefiere enhanced.md C05B (hunk setval).
- Congelamiento de infraestructura (Basalt/Hermes/reasoning_budget) sin cambios; sin conversiones GPU nuevas.
- Parche title_leveling.py no se lleva a instalaciones limpias.

## Artefactos y rutas (persistencia)
- Repo Pikatchupi/Skynet (commit R05): procedimiento, instalación limpia, propuesta skill,
  manifiesto corpus HTML, mirror HTML completo (2.8 MB), STATE R05, este informe.
- CT255: /opt/haystack/html-corpus/ (mirror+sums+log+asset-list);
  k24-converters/r05-consolidation-20261216-2300/ (STATE.md, manifiestos, evidencia/).
- CT251: /root/skynet-evidence/hermes-ingestion-04-20261216/ (evidencia R04 + manifiesto).

## Conclusión
FASE 2 CERRABLE: conjunto documental completo (Markdown experimental admitido + corpus HTML oficial
completo de 2 libros), procedimiento reproducible end-to-end documentado, instalación limpia
documentada con versiones fijadas, evidencia preservada permanentemente con hashes.
Siguiente fase: validación con QMD sobre el corpus HTML con page provenance explícito (isolated,
sin sobrescribir índice operativo) + aprobación de la propuesta de skill.