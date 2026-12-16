# SKY-KNOWLEDGE01 — Skill skynet-ingestion: ruta de instalación y recuperación nativa (R05)
Fecha: 2026-12-16 23:45 UTC. Estado: APLICADA, aprobada y aceptada (fase 2 aceptada formalmente
por el operador). Este documento permite recuperar la skill durante una instalación limpia.

## Estado verificado (2026-12-16)
- Ruta activa (CT251, host Hermes, perfil default):
  /root/.hermes/skills/research/skynet-ingestion/SKILL.md
  9023 bytes, mtime 2026-12-16 23:43:45 UTC, sha256
  7dfed85da708534cef021b3619cc3a08fc45a415fa238ae311803348794b0dc0
- Cambios R05 aplicados y verificados por marcadores: C1 rutas corpus HTML+evidencia;
  C2 sección "Corpus HTML oficial admitido (R04/R05)"; C3 pitfalls (wget -x hostname, /sp_common,
  evidencia scratch→persistente, parche title_leveling 65321bd0... vs original 09ba367f...);
  C4 referencia al runbook maestro INGESTION-PROCEDURE-R05.
- Recursos auxiliares: NINGUNO. El directorio de la skill contiene solo SKILL.md
  (skill_view: linked_files=null). No hay templates/scripts/assets que versionar.
- Trazabilidad de aplicación: propuesta aprobada por el operador con corrección de hashes →
  skill_manage staged 23:20 UTC (pending_id 84fba9ee, skills.write_approval activo) →
  staging confirmado por el operador → aplicado en disco 23:43:45 UTC → verificado con
  skill_view + marcadores.

## Versionado en GitHub
- Repo: Pikatchupi/Skynet (privado).
- Ruta en el repo: `skills/research/skynet-ingestion/SKILL.md`
  (espeja la ruta relativa del perfil: `research/skynet-ingestion/`).
- Autoridad: el contenido del repo es la referencia para instalación limpia; los hashes de
  verificación son los de este documento + marcadores.

## Procedimiento nativo de recuperación (instalación limpia)
1. En el host Hermes destino, obtener el repo:
   `git clone git@github-skynet:Pikatchupi/Skynet.git` (o `git fetch origin main` del clon
   existente en CT255:/opt/skynet-repo).
2. Copiar el directorio de la skill al perfil Hermes:
   - Perfil default: `mkdir -p ~/.hermes/skills/research && cp -a <repo>/skills/research/skynet-ingestion ~/.hermes/skills/research/`
   - Perfil no default: mismo esquema bajo `~/.hermes/profiles/<name>/skills/research/skynet-ingestion/`
3. Verificación (solo lectura):
   - `skill_view(name='skynet-ingestion')` devuelve el contenido completo.
   - Comprobación rápida de los cambios R05:
     `grep -c 65321bd0 ~/.hermes/skills/research/skynet-ingestion/SKILL.md` → 1
     `grep -c "Corpus HTML oficial admitido" ~/.hermes/skills/research/skynet-ingestion/SKILL.md` → 1
   - sha256 esperado: 7dfed85da708534cef021b3619cc3a08fc45a415fa238ae311803348794b0dc0
     (si el paquete de Hermes cambia el formato del fichero, validar por marcadores).
4. Ediciones futuras: exclusivamente vía `skill_manage` (mecanismo nativo), nunca edición
   directa del fichero; cambios sujetos a `skills.write_approval` cuando esté activo.

## Restricciones asociadas (no modifican este procedimiento)
- No repetir auditorías/conversiones/validaciones previas.
- No modificar la skill, QMD, configuraciones, servicios ni bibliotecas durante el cierre.
- La recuperación de esta skill NO inicia la fase siguiente (indexación QMD con page provenance).