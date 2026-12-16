# MANIFEST — Corpus HTML completo (HERMES-INGESTION-05, hito 2)
Fecha de recuperación: 2026-12-16 ~23:05 UTC. Orquestador: Hermes (skill skynet-ingestion).
Método: wget (herramienta existente, GNU wget del sistema). Sin conversión, sin GPU,
sin convertidores propios. Estructura de URL replicada bajo el mirror para que las
referencias relativas entre páginas resuelvan localmente.

## UBICACIÓN
- CT255: /opt/haystack/html-corpus/mirror-20261216/  (95 archivos: 41 contenido + 54 assets)
- Hashes: /opt/haystack/html-corpus/SHA256SUMS-mirror-20261216.txt (95 entradas)
- Log de fetch: /opt/haystack/html-corpus/fetch-20261216.log (0 fallos)
- Lista de assets: /opt/haystack/html-corpus/asset-list-20261216.txt (54)

## DOC 1 — SOA WLST E96877-03
- Fuente: https://docs.oracle.com/en/middleware/soa-suite/soa/12.2.1.3/soacr/
- Edición verificada localmente: E96877-03, August 2019 (index.html)
- Libro: Oracle Fusion Middleware WLST Command Reference for SOA Suite, 12c (12.2.1.3.0)
- Contenido local (7): index.html, preface.html, toc.htm,
  oracle-soa-suite-custom-wlst-commands.html (cap.1 SOA),
  custom-wlst-commands.html (cap.2 BPM),
  oracle-enterprise-scheduler-custom-wlst-commands.html (cap.3 ES),
  custom-wlst-commands1.html (cap.4 MFT)
- Cobertura TOC: 6/6 archivos referenciados presentes; anclajes 614/614 verificados.
- Controles de defecto (vs cuarentena MinerU): getUnsuccessfulHCResultReport=5,
  sca_assignDefaultComposite=5, sca_listDeployedComposites=4, deleteHCRequestResults=5. PASS.

## DOC 2 — Data Guard E41134-03
- Fuente: https://docs.oracle.com/cd/E11882_01/server.112/e41134/
- Edición verificada localmente: E41134-03, February 2014 (title.htm)
- Libro: Oracle Data Guard Concepts and Administration, 11g Release 2 (11.2)
- Contenido local (34): title, whatsnew, preface, toc, index + 17 capítulos
  (concepts, standby, create_ps, create_ls, protection, log_transport, log_apply,
  role_management, manage_ps, manage_ls, rman, rollup, scenarios, init_params,
  log_arch_dest_param, sql_stmts, views) + apéndices A-F (troubleshooting, upgrades,
  data_support, rac_support, rcmbackp, trace) + listas (loe, lof, lot) + partpage1-3
- Cobertura TOC: 33/33 archivos referenciados presentes; anclajes 400/400 verificados.
- Controles de defecto (vs cuarentena MinerU): init_params DB_FILE_NAME_CONVERT=2 +
  nota completa; data_support CREATE CONTEXT/DROP CONTEXT separados, sin CONTEXTDROP;
  sql_stmts "USING CURRENT LOGFILE" íntegro, sin CURRENTLOGFILE ni inSection;
  rman 197 <code> + 51 <pre>. PASS (8/8 grupos con los 4 de SOA).

## Consistencia con R04
toc.htm, rman.htm (DG) y toc.htm, oracle-soa-suite-custom-wlst-commands.html (SOA)
descargados en R05 son BYTE-IDÉNTICOS a las muestras R04 (cmp OK).

## Política de assets
Se descargaron los 54 assets (css/js/gifs/img) referenciados por las páginas de
contenido, excluyendo chrome del sitio (índices de biblioteca, copyright, feedback).
Limitación registrada: las referencias absolutas "/sp_common/..." de las páginas OHC
resuelven sólo si se sirve el mirror con docs.oracle.com como raíz; las relativas
"../../dcommon/..." de DG resuelven nativamente. Los assets NO afectan la fidelidad
del contenido textual (HTML de contenido completo e íntegro).

## Procedencia y citación (límites explícitos)
- Citación canónica: URL + anclaje (GUID-i en OHC, iXXXX en docs 11g). NO se inventan
  números de página: el HTML oficial no es paginado; el mapeo página-PDF↔HTML NO se
  establece en esta fase (queda como limitación para la validación QMD).
- PDF oficiales de la misma edición (R04, sha256 == biblioteca):
  SOA: .../soacr/wlst-command-reference-oracle-soa-suite.pdf = cdd55b71...a64de (183p)
  DG:  .../e41134.pdf = 21ad318f...f0064 (336p)
  Conservados en evidence/hermes-ingestion-04-20261216/html-search/.
- Estado documental: ambos ADMITIDOS vía fuente HTML oficial (decisión R04, no reconsiderada).
  Markdown MinerU excluido del corpus; artefactos de conversión intactos en
  k24-converters/c04g-volume-*/ y c05d-final-*/.