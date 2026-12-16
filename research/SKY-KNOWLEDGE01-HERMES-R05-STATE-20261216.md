# R05 STATE FINAL — consolidación y cierre fase 2 (HERMES-INGESTION-05)
2026-12-16 23:20 UTC. LAB/POC. Hermes orquestador (skill skynet-ingestion); artefactos en CT255.
Base: checkpoint R04 f0d1f121509a0b2bb73eeee2b79768861c1fa17a (origin/main Pikatchupi/Skynet).

## Hitos completados
- 23:01 checkpoint R04 leído (origin/main).
- HITO 1 — Evidencia R04 preservada permanentemente.
  CT251 /root/skynet-evidence/hermes-ingestion-04-20261216/ (17 archivos, fuera de scratch) +
  CT255 .../r05-consolidation-20261216-2300/evidence/. SHA256SUMS-CT251.txt.
  Re-verificación completa 23:19 UTC: sha256sum -c OK=17/17 (solo lectura).
  PDFs oficiales sha256 == biblioteca (provenance).
- HITO 2 — Corpus HTML completo espejado con wget (herramienta existente; sin convertidores/GPU).
  CT255 /opt/haystack/html-corpus/mirror-20261216/ = 95 archivos (41 contenido + 54 assets),
  0 fallos de fetch. SHA256SUMS-mirror-20261216.txt (95), fetch-20261216.log, asset-list.
  Estructura de URL replicada (referencias relativas resuelven localmente).
- HITO 3 — Validación de cobertura y defectos sobre los artefactos locales.
  Cobertura TOC: SOA 6/6, DG 33/33 archivos presentes. Anclajes del TOC verificados en página
  destino. Controles de defecto 8/8 PASS. Ediciones verificadas (E96877-03/Aug 2019; E41134-03/Feb 2014).
  Integridad estructural 41/41 (<title>+tamaño). Byte-identidad con muestras R04.
  MANIFEST-html-corpus-20261216.md. Límite: HTML no paginado → sin mapeo página-PDF; no inventar páginas.
- HITO 4 — Procedimiento consolidado recepción→admisión/cuarentena (8 secciones).
  research/SKY-KNOWLEDGE01-INGESTION-PROCEDURE-R05-20261216.md.
- HITO 5 — Instalación limpia documentada (comandos/versiones/configs recuperados de evidencia in situ).
  research/SKY-KNOWLEDGE01-CLEAN-INSTALL-R05-20261216.md: uv 0.13.15; venv Python 3.12.16;
  lock 115 paquetes (mineru 4.4.6, docvortex 0.8.9, mineru-vl-utils 2.1.0); config ONNX/GPU;
  comando mineru-kit exacto; LLM CT250:8134; conectividad sin claves. Comandos uv exactos de la
  instalación original no conservados literalmente → marcados como reconstrucción con evidencia del log.
- HITO 6 — Propuesta de skill: APROBADA por el operador con corrección obligatoria previa.
  research/SKY-KNOWLEDGE01-SKILL-UPDATE-PROPOSAL-R05-20261216.md (+§Resultado de aplicación).
- HITO 7 — Informe final: research/SKY-KNOWLEDGE01-HERMES-R05-CLOSURE-20261216.md.

## Corrección obligatoria aplicada (operador, 2026-12-16)
- Hashes title_leveling.py corregidos en CLEAN-INSTALL (§6+checklist), PROCEDIMIENTO (§8),
  PROPUESTA-SKILL (Cambio 3) e INFORME:
  PARCHE = 65321bd03859803b80583a013f298995ae31a694c0ca43a5db8a72ef19a5982b (NO llevar a limpio);
  ORIGINAL RESTAURADO = 09ba367f6f8e1ae230e7c4c88ab739809845744d9e6b9b21b5adf95a7c351607.
- Verificado contra checkpoint R04: "MinerU installed title_leveling.py restored; operator verified
  SHA256 09ba367f... UV cached copy matched patch evidence SHA256 65321bd0...".

## Skill: aplicada vía mecanismo nativo (staging pendiente de confirmación)
- skill_manage con 4 operaciones patch atómicas (C1 rutas corpus+evidencia; C2 sección
  "Corpus HTML oficial admitido"; C3 +4 pitfalls con hash corregido; C4 referencia runbook maestro).
- 23:20 UTC: staged, pending_id 84fba9ee; skills.write_approval activo → se guarda tras
  confirmación del operador (/skills pending). Commit del SKILL.md actualizado en el repo queda
  pendiente hasta que el staging aplique.

## Restricciones cumplidas
Sin conversiones/auditorías repetidas; sin tocar configuraciones, bibliotecas, servicios ni QMD;
sin GPU; sin convertidores propios; siguiente fase NO iniciada. Pendientes de fase siguiente:
indexación QMD del corpus HTML con page provenance explícito + bench QMD aislado (sin sobrescribir
índice operativo). Criterios de cierre del checkpoint R05 paso 3 cumplidos y documentados;
aprobación formal del cierre corresponde al supervisor/operador.