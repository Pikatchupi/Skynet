# SKY-HERMES-INSTALL01-D — Arquitectura objetivo y rectificación del objetivo de migración (2026-12-17)

Estado: revisión documental completada; SIN operaciones (no se elimina, instala, reinicia ni modifica nada).
Entrada: /root/skynet-install01-basalt-evidence.tar.gz (operador) + decisiones previas (K31, OW01–OW06, INSTALL01-A/B/C).

## 0. Rectificación del objetivo

El objetivo NO es reconstruir todos los contenedores existentes. Es:

1. Desplegar infraestructura limpia mediante NUEVOS LXC.
2. Agrupar servicios por función (7 contenedores objetivo, §1).
3. Migrar exclusivamente los componentes seleccionados.
4. Retirar experimentos y restos históricos, previa verificación de dependencias (§5).

## 1. Arquitectura objetivo (7 LXC nuevos)

| LXC objetivo | Función | Componentes | Origen actual (evidenciado) |
|---|---|---|---|
| skynet-inference | Inferencia | Basalt + DFlash2 (receta recuperada, §3) | CT250 skynet-inference.service :8134, alias qwen4-base |
| skynet-agent | Agente | Hermes | CT251 (CT251 no se desplaza de función; QMD MCP sale de aquí hacia skynet-knowledge) |
| skynet-knowledge | Conocimiento | MinerU + QMD + embeddings y reranker NATIVOS (no TEI) | MinerU CT255 (exp. 4.4.6, DocVortex 0.8.9, mineru-vl-utils 2.1.0); QMD CT251 :8181 (OW03, fork skynet K22-A 7ed6557 + parche store.js 3601654db...); embeddings K31 EmbeddingGemma300M Q8_0 (SHA b5ce9d77a3fc4b3b39ccb5643c36777911cc4eb46a66962eadfa3f5f60490d63) |
| skynet-search | Búsqueda | Hound/DonSeTch | CT259 donsetch-mcp.service 5.7.13 (a4bad42) :8765 /mcp (OW02); Forage EXCLUIDO (§5) |
| skynet-chat | Chat | Open WebUI (+Vision Bridge) | CT257 0.14.0 venv nativo :8080 (OW02/OW06 PASS); Vision Bridge Classic298 pin 2dedd037 (OW04) |
| skynet-vision | Multimodal | Servidor multimodal (LFM) | CT253 llama.cpp server CPU :8080, LFM2.5-VL-3B-Q4_K_M + mmproj Q8_0 (OW04) |
| skynet-office | Ofimática | Open Terminal + herramientas ofimáticas | CT260 Open Terminal 0.19.2 :8000 + /opt/skynet-office/venv + LibreOffice 26.8.3.1 + Poppler (OW05) |

## 2. Matriz actual → objetivo (trazabilidad)

| Componente | Estado actual | Acción objetivo | Decisiones que lo respaldan |
|---|---|---|---|
| Basalt DFlash2 (CT250) | Operativo :8134 | MIGRAR a skynet-inference | Receta §3; DEPLOYMENT-BASALT-MODEL-ID (alias qwen4-base 039bed8) |
| Basalt 3B baseline (CT250 bin/) | Variante histórica | RETIRAR tras verificación | Experimento b23/3b; no referenciado por config operativa |
| Hermes (CT251) | Operativo | MANTENER función agente; QMD MCP se muda | OW03-E9 (QMD en CT251 es consolidación, no definitiva) |
| QMD (CT251 :8181) | Operativo | MIGRAR a skynet-knowledge | OW03; fork skynet K22-A; nft filter documentado |
| MinerU (CT255) | Experimental | PROMOVER a componente de skynet-knowledge | Workflow de admisión OW03-D definido (no ejecutado end-to-end aún) |
| Embeddings/reranker nativos | Piloto K31 (Gemma300M Q8_0) | MIGRAR/instalar en skynet-knowledge | K31: Gemma P2 22.44ms vs TEI 57ms; top1 10/10 vs 9/10; artefactos /home/qmd-test/k31-r2-20261216-135703 (CT259) |
| TEI (CT256) | Embeddings+reranker (reranker transitorio) | EXCLUIR (auditar consumidores antes de retirar) | K31: "No TEI retirement until consumer audit"; §5 |
| DonSeTch/Hound (CT259 :8765) | Operativo | MIGRAR a skynet-search | OW02-A/B PASS |
| Forage (CT259 :3672) | Activo | EXCLUIR (verificar consumidores antes de retirar) | OW02 lo retuvo por defecto; §5 |
| Open WebUI (CT257) | Operativo :8080 | MIGRAR a skynet-chat | OW02/OW06 PASS; 0.14.0 + inventario pip (INSTALL01-C) |
| Vision LFM (CT253) | Operativo CPU :8080 | MIGRAR a skynet-vision | OW04 PASS funcional con limitaciones de fidelidad |
| Open Terminal + ofimática (CT260) | Operativo :8000 | MIGRAR a skynet-office | OW05 aceptado (LAB); inventario pip (INSTALL01-C) |
| SearXNG (CT102) | Instalado, version no evidenceada | EXCLUIR (verificar consumidores) | §5 |
| OpenSearch/Haystack/Hayhooks/RAGFlow (CT102/255/259) | Históricos/experimentales | RETIRAR tras verificación | OW03/K31: enfoques Haystack superseded |
| CT258 (vm, apagada), CT254 (vm, apagada) | VMs sin usar | No migrar (fuera de alcance LXC) | Auditoría INSTALL01-B §4 |

## 3. Receta operativa de Basalt (RECUPERADA — INSTALL01-D)

Fuente: /root/skynet-install01-basalt-evidence.tar.gz; preservada íntegra en research/artifacts/install01d-basalt/ (scan de secretos limpio, incluido strings sobre el binario .prof).

### 3.1 Corrección del modelo de procesos (error anterior)

Corrección del operador: el proceso que sirve :8134 NO es la inferencia directa en Python. Existen DOS procesos:
- servidor HTTP Python (wrapper /opt/basalt-ada/bin/basalt, entry point sobre /usr/bin/python3.13); y
- motor de inferencia ELF nativo como proceso hijo (binarios compilados de /opt/basalt-ada/bin, p. ej. bin/basalt 136M).

Evidencia indirecta coherente: ss mostraba "python" en :8134; bin/ contiene ELF de 136-137M. El árbol de procesos en vivo no está en el tar; queda como verificación pendiente del operador (ps/tree). La descripción anterior ("el binario operativo es un entry point Python") era incompleta: el Python es solo el servidor HTTP.

### 3.2 Componentes de la receta (preservados)

- Unidad: skynet-inference.service (ExecStart /opt/basalt-ada/bin/basalt serve --config /root/skynet-lab/b15d-operational.json --max-running 1 --health-loading 503; WorkingDirectory /opt/basalt-ada).
- Drop-in operativo: 90-lab-concurrency.conf (ExecStart= vacío; --max-running 8).
- Config b15d-operational.json (729 B, íntegra): modelo /mnt/modelos/basalt/dflash2-experiments/basalt-final-20261212T104324Z/Qwen4-35B-A3B-UD-Q4_K_XL-v3-DFlash2.basalt; gpu 0; max-context 131072; kv int8; alias qwen4-base; expert-profile qwen4exp-40x256.prof; resident-experts true; pool-workers 4; ram-reserve-mib 6144; prefill-cpu-share 0.6; spec 8; ple-io ram; vram-reserve-mib 1024; drafter dflash2; server 0.0.0.0:8134.
- Build (build-basalt.sh + CMakeCaches): repo https://github.com/KurrynDev13/Basalt-Ada.git --depth 1; CUDA 13.5 (/usr/local/cuda-13.5/bin/nvcc); CMAKE_CUDA_ARCHITECTURES=89 (RTX 4060 Ti); Release; BASALT_MODELS=qwen4exp (build/) o qwen4exp;qwen35 (build-multi/); ninja; objetivos basalt, basalt-vision, basalt-probe, basalt-bench, basalt-plan, basalt-load, basalt-gguf, basalt-dequant.
- Perfil de expertos: qwen4exp-40x256.prof (binario 81940 B, preservado).
- Logs de build preservados: basalt-build-20261211.log (incremental) y basalt-multi-build.log (455 objetivos).

### 3.3 Lagunas de la receta

- SHA256 del artefacto .basalt (Qwen4-35B-A3B-UD-Q4_K_XL-v3-DFlash2.basalt) y de Qwen4-35B-A3B-UD-Q4_K_XL gguf de origen: no capturados.
- Procedencia exacta del artefacto .basalt (toolchain de conversión/cuantización DFlash2): no evidenceada (repo Basalt-Ada puede incluir herramientas; verificar).
- Árbol de procesos en vivo (Python ↔ ELF hijo): pendiente ps/tree del operador.
- Versiones de dependencias del wrapper Python (pip freeze de /usr/bin/python3.13 en CT250): NO se capturó; CT250 usa Python del sistema.

## 4. Revisión de decisiones previas: K31 y OW01–OW06

- OW01: PASS según handoff del usuario (sin documento dedicado en el repo).
- OW02 (Hound/DonSeTch): PASS. DonSeTch 5.7.13 a4bad42 pinned, donsetch-mcp.service, token en /etc/donsetch/mcp.env 0600 (NO copiar a Git), HTTP interno sin TLS, rotación de credenciales diferida a producción. Forage se retuvo por defecto → hoy EXCLUIDO del objetivo (§5).
- OW03 (QMD/MinerU): consolidación operacional QMD en CT251 (:8181, nft filter skynet_qmd); MinerU experimental en CT255; workflow de admisión de documentos definido (inmutable+SHA256, sanear solo si procede 81e38f9, conversión MinerU, verificación, colección aislada, indexación incremental) NO ejecutado end-to-end. K18 operativo no reemplazar por corpus MinerU experimental.
- OW04 (Vision Bridge): PASS funcional con limitaciones de fidelidad (D2: detalles finos incorrectos; tratar OCR/texto crítico como provisional). Plugin Classic298 pin 2dedd037; sin código propio.
- OW05 (Office/multiusuario): aceptado LAB/POC. Open Terminal 0.19.2, cuentas no-root, alias Basalt qwen4-base estable (039bed8). Pendientes: /tmp compartido, aislamiento no certificado.
- OW06 (aceptación skynet-chat): PASS funcional LAB/POC (83.3 s wall, 129.2 t/s, 16 function calls). Limitaciones documentadas (display_file flag no concluyente, etc.).
- K31 (embeddings): piloto EmbeddingGemma300M Q8_0 (SHA b5ce9d77...) sobre K15E PyMuPDF 77 records. GPU Vulkan P1 vs CPU; warm Gemma P2 22.44 ms vs TEI 57 ms; top1 10/10 vs 9/10; R8A 480 calls: Gemma P2/P3 160/160 top1 vs TEI 144/160; concurrencia máxima probada 8. Artefactos /home/qmd-test/k31-r2-20261216-135703 (CT259). NO validado: corpus completo y Basalt concurrente. Condición explícita: "No TEI retirement until consumer audit".

Conclusión: las decisiones OW/K31 son compatibles con la arquitectura objetivo: lo consolidado (OW02/03/05/06) se migra tal cual; lo experimental (MinerU) se promueve con su workflow de admisión; TEI/Forage/SearXNG/Haystack/OpenSearch/RAGFlow quedan fuera pendientes de auditoría de consumidores.

## 5. Excluidos de la reconstrucción — verificación de dependencias PENDIENTE antes de retirar

Nada se retira en esta fase. Verificación requerida (solo lectura, operador):

| Componente excluido | Consumo potencial a verificar |
|---|---|
| TEI (CT256 :6381/6382) | Clientes de embeddings/reranker: QMD (OW03-D2 usaba "remote BGE-M3" desde CT259), K31 consumer audit, Hermes/DonSeTch si alguna tool lo referencia |
| Forage (CT259 :3672) | Tools de Hermes, DonSeTch, Open WebUI connections que lo apunten |
| SearXNG (CT102 :8080) | Motores de Hound/DonSeTch, OpenSearch, cualquier config que lo use |
| OpenSearch (CT102) | Haystack/Hayhooks, dashboards, cualquier cliente REST |
| Haystack/Hayhooks/RAGFlow (CT255/259) | Agents o pipelines que los invoquen (OW03 los da por superseded, pero verificar) |
| Variantes experimentales Basalt (3b, b14/b15 previas, qwen35 multi) | Ninguna config operativa activa las referencia; confirmar que ningún alias/conexión las usa |

No se preparan recetas de reinstalación para componentes descartados.

## 6. Correcciones a documentación previa (hallazgos INSTALL01-C/D)

1. Scan de secretos: el escaneo anterior sobre evidencia/inventarios se ejecutó de forma verificable ahora: grep estricto sobre research/artifacts/install01c-evidence/ e infra/python/inventory-*.txt → sin coincidencias (exit 1). Los artefactos INSTALL01-D también escaneados (texto + strings en binario .prof): limpio.
2. bin-multi/ (CT250): "78M en disco, contiene basalt de 137M" (ls total 78M con fichero 137M — sparse/hardlink; el directorio adyacente bin/ suma 153M con basalt 136M + basalt.before-restore 137M).
3. TEI: "build desde fuente (git d7af1fc + Cargo.lock + binario ORT); NO se evidenceció paquete deb" (no hay salida dpkg en el tar).
4. Fichas de reconstrucción: 7 fichas §5.1–5.7 del doc INSTALL01-C (verificado); las correcciones están en §1 de dicho doc (la referencia "§1.7" del informe resumido anterior era imprecisa).
5. Alcance de la afirmación Docker: "ningún LXC inspeccionado (7) tiene docker en PATH, según operador los 9 LXC activos de prxsky1 tampoco". VMs 100/205/254/258 y prxovi1 SIN evidence sobre Docker.
6. Modelo de procesos Basalt: corregido en §3.1 (servidor HTTP Python + motor ELF hijo).

## 7. Siguientes pasos (requieren autorización; no ejecutar en esta fase)

1. Auditoría de consumidores de excluidos (§5) — solo lectura.
2. Recuperar SHA256 del artefacto .basalt y del GGUF origen + árbol de procesos CT250.
3. Definir los 7 LXC objetivo (IDs, recursos, redes) cuando se autorice el despliegue.
4. Ejecutar workflow de admisión MinerU end-to-end (OW03-D) antes de migrar knowledge.
5. Mantener CTX-COMP04 106496 en evaluación (sin cambios).