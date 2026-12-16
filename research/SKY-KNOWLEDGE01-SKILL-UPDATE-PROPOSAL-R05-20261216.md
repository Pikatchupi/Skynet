# PROPUESTA de actualización de la skill skynet-ingestion (HERMES-INGESTION-05, hito 6)
Fecha: 2026-12-16. ESTADO: PROPUESTA — pendiente de aprobación humana. NO aplicada.
Destino: skill `skynet-ingestion` (research/skynet-ingestion/SKILL.md).
Justificación: consolidar hechos validados en R04/R05 (corpus HTML completo, evidencia
persistente, instalación limpia, límites de paginación) sin reconsiderar decisiones previas.

---

## Cambio 1 — Sección "## Rutas (BASE)": añadir línea de corpus HTML
LOCALIZAR (final de la sección, tras la línea de la biblioteca de PDFs):
```
- Biblioteca de PDFs originales: `/opt/haystack/library`.
```
REEMPLAZAR POR:
```
- Biblioteca de PDFs originales: `/opt/haystack/library`.
- Corpus HTML oficial espejado (R05): CT255 `/opt/haystack/html-corpus/mirror-20261216/`
  (95 archivos: 41 contenido + 54 assets; `SHA256SUMS-mirror-20261216.txt` en el padre).
- Evidencia persistente R04: CT251 `/root/skynet-evidence/hermes-ingestion-04-20261216/`
  y CT255 `k24-converters/r05-consolidation-20261216-2300/evidence/` (17 archivos, hashes verificados).
```

## Cambio 2 — Nueva sección tras "## Cuarentena y recuperación"
INSERTAR:
```
## Corpus HTML oficial admitido (R04/R05)
- SOA WLST E96877-03 (183p) y Data Guard E41134-03 (336p): ADMITIDOS vía HTML oficial
  completo (decisión R04 no reconsiderada). Markdown MinerU de ambos EXCLUIDO del corpus;
  artefactos de conversión intactos (c04g/c05d).
- Espejo local: estructura de URL replicada (`wget -x -P`), cobertura TOC 6/6+33/33,
  anclajes 1014/1014, controles de defecto 8/8 PASS, ediciones verificadas, byte-identidad
  con muestras R04. PDFs oficiales sha256 == biblioteca (provenance).
- Límite explícito: el HTML oficial NO es paginado; NO se mapea página-PDF↔HTML y NO se
  inventan números de página. Citación canónica = URL + anclaje (GUID-i / iXXXX).
- Indexación QMD del corpus HTML pendiente de page provenance explícito (fase siguiente).
```

## Cambio 3 — Sección "## Pitfalls": añadir 4 viñetas
LOCALIZAR (última viñeta actual):
```
- Decisiones LLM individuales no deterministas; el workflow completo debe ser reproducible, no cada llamada.
```
REEMPLAZAR POR (añade las viñetas nuevas después):
```
- Decisiones LLM individuales no deterministas; el workflow completo debe ser reproducible, no cada llamada.
- `wget -x -P <dir>` incluye el hostname en la ruta local (`<dir>/docs.oracle.com/...`); los
  scripts de parseo de assets deben usar esa ruta completa.
- Referencias absolutas `/sp_common/...` de páginas OHC solo resuelven si se sirve el mirror
  con docs.oracle.com como raíz; las relativas `../../dcommon/...` de docs 11g resuelven nativo.
- Evidencia de R04 estaba en scratch de CT251 (poda 24 h): preservar SIEMPRE en
  /root/skynet-evidence/ (CT251) + evidencia en CT255 con SHA256SUMS verificados.
- Instalación limpia: title_leveling.py nativo del lock (mineru 4.4.6); el parche C05
  (SHA256 09ba367f...) NO se lleva a instalaciones limpias. Checklist en
  research/SKY-KNOWLEDGE01-CLEAN-INSTALL-R05-20261216.md del repo.
```

## Cambio 4 — Sección "## Fase 2": nota de referencias cruzadas
LOCALIZAR:
```
## Fase 2 — posproceso nativo MinerU (receta C05, interfaces version-pinned)
```
REEMPLAZAR POR:
```
## Fase 2 — posproceso nativo MinerU (receta C05, interfaces version-pinned)
Runbook maestro del repo: research/SKY-KNOWLEDGE01-INGESTION-PROCEDURE-R05-20261216.md
(procedimiento end-to-end recepción→admisión/cuarentena consolidado en R05).
```

---

## Reglas de aplicación (si se aprueba)
1. Aplicar SOLO tras aprobación humana explícita; un cambio por sesión de skill_manage.
2. Re-verificar LOCALIZAR con el contenido vigente de la skill al momento de aplicar
   (puede haber cambiado desde esta propuesta).
3. No combinar con otros cambios no propuestos.
4. Registrar la aprobación (fecha/autor) en el STATE del proyecto.

## Fuera de alcance de esta propuesta (deliberadamente)
- No cambia los gates de admisión ni la política de cuarentena (ya validados).
- No añade herramientas nuevas ni procedimientos GPU.
- No registra aún la indexación QMD (fase siguiente, con page provenance).