# SKY-KNOWLEDGE01 — Procedimiento consolidado de ingestión documental (HERMES-INGESTION-05)
Fecha: 2026-12-16. LAB/POC. Basado en: runbook C05 (2538e13), cierre R04 (f0d1f12), ejecución R05.
Hermes es orquestador Y evaluador de calidad documental: decide con evidencia. Sin motores nuevos.

## Alcance
Del documento recibido hasta su admisión o cuarentena, incluido el corpus admitido vía
HTML oficial. Cada etapa es idempotente y retomable; aislamiento de fallos por documento;
promoción atómica conservando la versión aprobada previa.

## 0. Recepción / Intake (estado: intake)
1. Identificar producto/version/edición y part number oficial (p.ej. E41134-03, E96877-03).
2. sha256 del original; almacenar inmutable en /opt/haystack/library (nunca modificar).
3. Registrar fingerprint de herramientas/config/modelo que se usarán (versiones § instalación limpia).
4. Si la fuente ya tiene artefacto aprobado con misma config → NO reprocesar (salvo versión
   explícita; sin sobrescritura automática).

## 1. Fase 1 — Conversión (estado: converted) — solo con GPU disponible y Basalt sin carga GPU
Receta exacta (launcher c04g-volume-20261216-155429/run.sh):
- Entorno: venv uv en $BASE/mineru (Python 3.12.16; mineru 4.4.6; ver documento de instalación limpia).
- Config: MINERU_CONFIG=mineru-config.yaml → model.source=huggingface, small_backend=onnx, onnx_device=gpu.
- Comando por documento:
  `$BASE/mineru/bin/mineru-kit parse <PDF> --tier advanced --ocr-mode txt --pages all --format zip --output outputs/<doc>.zip`
- Validación inmediata: RC=0 + ZIP íntegro (`python -m zipfile -t`). RC≠0 → nunca publicar;
  un único reintento acotado si fallos transitorios diagnosticados.
- Registro: results.tsv (doc/páginas/RC/segundos/bytes/estado CONVERTED|INVALID_ZIP|FAILED) + logs/.
- OJO: run.sh deriva RUN de su propio directorio y sobreescribe outputs/results.tsv por documento;
  campañas nuevas usan directorio/run propio o reutilizan ZIPs existentes.

## 2. Auditoría (estado: audited)
- `$BASE/mineru/bin/python audit-volume.py <run_dir>` → audit-<ts>/ con 01..08 JSON + 09-summary.tsv.
- Señales: cobertura (middle_json/structured_content con N páginas), recall vs `pdftotext -layout`,
  identificadores técnicos, tablas, páginas below_95/90/80/50, bloques descartados.
- Los heurísticos son CANDIDATOS, no errores; no existe umbral numérico universal de rechazo.
- Investigar defectos materiales contra el original (pdftotext, imagen de página si hace falta).

## 3. Fase 2 — Posproceso nativo MinerU (estado: postprocessed) — NO usa GPU del CT255
Interfaces version-pinned (verificar firmas con inspect; NO patchear):
```python
from docvortex.schema import MiddleJson        # from_dict(json.loads(...)) requiere full_document
from mineru.config import LLMAidedConfig, LLMAidedFeaturesConfig
from mineru.backend.postprocess.llm_aided import apply_llm_aided_postprocess, LLMAidedReport
from mineru.render.markdown import render_markdown
```
- LLM obligatoria: api_key="local", base_url=http://192.168.0.164:8134/v1 (CT250 Basalt),
  model=qwen4-base, enable_thinking=False, max_concurrency=1. NUNCA el endpoint remoto por defecto.
  Health previo: `curl -s http://192.168.0.164:8134/v1/models`.
- Temperaturas nativas: cells 0.1, titles 0.7. Mismo objeto en memoria: cells=True/titles=False →
  reportar → titles=True/cells=False → reportar. Artefactos por doc: baseline/merged/enhanced
  .md+.json + report.json.
- Serializar SIEMPRE `obj.to_dict(skip_defaults=True)` y recargar con MiddleJson.from_dict (roundtrip).
  Con skip_defaults=False fallan validaciones continues_prev (57 errores en C05C) → enhanced.json
  de C05B NO es recargable; usar solo su Markdown.
- Verificaciones: roundtrip, hash del PDF origen inmutable, diff normalizado vs baseline,
  cambios solo en niveles de encabezado, contadores headings before/after.
- Las respuestas LLM válidas NO equivalen a exactitud semántica; igualdad de render NO equivale
  a aceptación de schema/fidelidad. El workflow es reproducible; cada llamada LLM, no.

## 4. Gates de admisión (estado: review → admitted/quarantined)
- Objetivo automatizable: RC0 conversión; ZIP íntegro; cobertura de páginas; roundtrip;
  hash de origen intacto; diff explicable.
- Semántico: investigar contrastando con el original; intentar corrección acotada; re-validar.
  Ambigüedades → revisión supervisora; no certificar semántica no atendida.
- Manifest obligatorio: source hash, artefacto elegido (hash/path), decisión+razón,
  provenance (URL/edición/fecha), defectos no resueltos.
- Admisión experimental ≠ publicación ni garantía de fidelidad.

## 5. Cuarentena y recuperación (política del runbook C05)
Docs con defectos de fidelidad no resueltos: conservar TODO (original, artefactos, evidencia),
reason+status, excluir del corpus. Recuperación ordenada:
1. Buscar HTML oficial equivalente (mismo producto/version/edition) y validar disponibilidad.
2. Si no, UN test acotado de conversor alternativo existente/mantenido.
3. Reparación individual asistida por LLM solo si vale la pena.
Nunca inferir texto faltante; preservar identificadores/código; re-auditar antes de readmisión.
Sin herramientas de reparación genéricas. Los defectos no bloquean documentos sanos.

## 6. Recuperación vía HTML oficial — receta validada R04/R05
1. Localizar el libro HTML oficial (OHC para docs modernos; /cd/E.../ de docs.oracle.com para 10g/11g).
2. Provenance del PDF: descargar el PDF oficial del mismo part number y comparar sha256 con
   biblioteca (byte a byte) → confirma que los defectos son de conversión, no del fuente.
3. Verificar edición (part number + fecha) en index/title local.
4. Espejar contenido completo con wget (herramienta existente; sin convertidores, sin GPU):
   - Extraer del TOC los archivos de contenido únicos (quitar fragmentos; excluir dcommon/nav/chrome).
   - `wget -x -P <mirror> <URL>` por archivo: replica la ruta URL bajo el mirror →
     las referencias relativas `../../dcommon/...` resuelven localmente.
   - Extraer assets (css/js/img) referenciados por las páginas de contenido y descargarlos igual.
   - OJO: `wget -x -P` incluye el hostname en la ruta local (mirror/docs.oracle.com/...).
5. Validación sobre el artefacto local:
   - Cobertura: todo archivo de contenido referenciado por el TOC presente (SOA 6/6, DG 33/33).
   - Anclajes del TOC presentes en la página destino (SOA 614/614, DG 400/400).
   - Controles de defecto medidos en la conversión fallida (identificadores truncados, fusiones,
     código) en su forma correcta en el HTML; incluir controles negativos (patrones defectuosos ausentes).
   - Integridad estructural: <title> y tamaño mínimo en cada página.
   - Consistencia: byte-identidad con cualquier muestra previa del mismo libro.
6. Citación: URL + anclaje (GUID-i / iXXXX). El HTML oficial NO es paginado: NO se inventan
   números de página; el mapeo página-PDF↔HTML queda como limitación explícita para QMD.
7. Decisión: admitir vía HTML si edición+cobertura+defectos validan; conservar TODO el material
   de conversión excluido (intacto); registrar condición de indexación pendiente.

## 7. Estado del corpus al cierre de fase 2 (R05)
- Corpus Markdown experimental admitido (runbook C05): 8 docs / 6552 páginas.
  PostgreSQL: preferir enhanced.md de C05B (hunk setval) sobre C05D.
- Admitidos vía HTML oficial completo (R05): SOA WLST E96877-03 (mirror 7 archivos) y
  Data Guard E41134-03 (mirror 34 archivos). Markdown MinerU de ambos excluido, artefactos intactos.
- Cuarentena activa: ninguna pendiente de recuperación; los dos casos de cuarentena R04 fueron
  recuperados vía HTML oficial.
- Pendiente fase siguiente: indexación QMD del corpus HTML con page provenance explícito;
  benchmark QMD aislado sin sobrescribir índice operativo.

## 8. Reproductibilidad y restricciones permanentes
- Reprocedurable: launcher, config, interfaces, gates, validaciones, receta HTML.
- No determinista: decisiones LLM individuales.
- Versiones fijadas por lock (115 paquetes); interfaces C05 version-pinned sin soporte a largo plazo.
- El parche title_leveling.py (SHA256 65321bd0...) NO debe llevarse a instalaciones limpias;
  el archivo restaurado original es 09ba367f... (checkpoint R04).
- Prohibido: convertidores propios, GPU sin autorización, tocar QMD operativo/servicios/Basalt,
  inventar referencias de página, indexar QMD en esta fase.