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
- Instalación limpia: el parche C05 de title_leveling.py (SHA256 65321bd0...) NO se lleva a
  instalaciones limpias; el original restaurado verificado es 09ba367f... (checkpoint R04).
  Checklist en research/SKY-KNOWLEDGE01-CLEAN-INSTALL-R05-20261216.md del repo.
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

## Resultado de aplicación
- 2026-12-16: el operador APRUEBA los 4 cambios con una corrección obligatoria previa:
  el SHA256 09ba367f6f8e1ae230e7c4c88ab739809845744d9e6b9b21b5adf95a7c351607 corresponde al
  title_leveling.py ORIGINAL RESTAURADO, no al parche; el hash del parche era
  65321bd03859803b80583a013f298995ae31a694c0ca43a5db8a72ef19a5982b.
- Corrección verificada contra checkpoint R04 (origin/main): "MinerU installed title_leveling.py
  restored; operator verified SHA256 09ba367f... UV cached copy matched patch evidence SHA256 65321bd0...".
- Docs corregidos antes de aplicar: este documento (Cambio 3), INSTALACION-LIMPIA §6+checklist,
  PROCEDIMIENTO §8, INFORME-R05.
- Aplicación: skill_manage (mecanismo nativo Hermes) sobre `skynet-ingestion`, 4 operaciones patch
  atómicas (C1 rutas, C2 sección nueva, C3 pitfalls con hash corregido, C4 referencia runbook).
- Estado 2026-12-16 23:20 UTC: staging confirmado con pending_id 84fba9ee; `skills.write_approval`
  activo → los cambios se guardarían tras la confirmación del operador (`/skills pending`).
- 2026-12-16 23:43:45 UTC: staging CONFIRMADO por el operador; cambios APLICADOS en disco y
  verificados por marcadores en SKILL.md (9023 bytes, sha256
  7dfed85da708534cef021b3619cc3a08fc45a415fa238ae311803348794b0dc0):
  C1 "Corpus HTML oficial espejado" + rutas de evidencia; C2 sección "Corpus HTML oficial admitido";
  C3 pitfalls con parche 65321bd0... y wget -x; C4 referencia INGESTION-PROCEDURE-R05.
  Recursos auxiliares: ninguno (el directorio contiene solo SKILL.md).
- Versionado en GitHub: skills/research/skynet-ingestion/SKILL.md del repo Pikatchupi/Skynet
  (commit de versionado y documento de recuperación: ver STATE final R05).
- Resultado registrado en GitHub (commit de corrección + STATE final del repo).