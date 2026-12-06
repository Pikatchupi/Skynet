# Historial
## 2026-12-02
- Confirmado inventario llama.cpp b12413 y disponibilidad de modelos.
- Completada exploración GPT-OSS y diagnóstico de interacción JSON Schema/tools.
- Seleccionados seis perfiles nocturnos; ejecución todavía no confirmada.
- Investigación comunitaria ampliada a nuevos candidatos y rankings.
- Creado repositorio privado de continuidad y verificada escritura desde ChatGPT.
- Decisión: sin credenciales adicionales ni integración KeePass por ahora.

## 2026-12-03
- Terminado benchmark nocturno 1020/1020. Gemma CPU MoE 120/120 contenido, 0 críticos, 2.13x frente a Fit; GPT-OSS holdout 282/300. Resultados completos en CURRENT_STATE.md.
- Markdown ya interpretable por bench.py; no alterar modelo ni benchmark por métrica estricta. JSON Schema aparcado.
- Baseline extraído de log sin nuevas inferencias: 14.83 TG t/s, 102.20 PP t/s, 192 inferencias, 77527 tokens generados, 45.30 s/caso.
- Confirmado inventario aceleración b12413 y recursos reales CT250. Investigación externa registrada, S01 tuner MoE preparado y comando entregado; resultado no confirmado. MTP/DFlash y ngram pendientes.
- Decisión: priorizar Gemma, conservar Q8_0 y configuración original, comparar perfiles derivados, validar fiabilidad y luego competencia técnica real.

- Acordada estrategia permanente de motor operativo Gemma primero y laboratorio nocturno de otros candidatos después, con mismo roadbook y promoción basada en evidencias. Automatización y coordinación PBS pendientes; no interrumpir S01.

## HITO — Gemma S08-3 validada en rendimiento y contenido, 2026-12-03
S11 completo: screen 120/120, holdout 300/300, 420/420 contenido correcto, cero críticos, strict_pass=0 por Markdown. Screen PP244.05 TG55.28 t/s, 20673 PP y 76136 TG tokens, aceptación 54483/64548 (84.41%). Holdout PP241.61 TG55.17, 50347 PP y 194776 TG tokens, aceptación 139462/164913 (84.57%). Global ponderado aproximado PP242.32 TG55.20 t/s, 71020 PP y 270912 TG tokens, aceptación 193945/229461=84.52%. Velocidad sostenida 3.72x BASE 14.83, comparación orientativa entre muestras; screen tiempo 1469.44 vs 5435.57s BASE. Perfil seleccionado gemma-speed-s08-3: Q8_0 64K F16 KV flash on CPU MoE cache10240 share0 MTP auxiliar Q8 n-max3 draft-ngl auto. Cerrar fase velocidad y benchmark de contenido, DFlash aparcado OOM. Usuario confirma backup habilitado en prxovi1; incidencia PBS 02/12 pendiente separada. No afirmar cumplimiento estricto JSON, competencia técnica, herramientas reales ni contexto largo todavía. Servicio principal no modificado. Próximo paso exacto: inspeccionar servicios existentes y configuración de despliegue (systemctl list-unit-files/list-units llama, systemctl cat servicio actual y ss -lntp), conservar rollback y preparar perfil Gemma para pruebas reales y competencia técnica SAP/Oracle/Linux/Solaris/Postgres, UI/Hermes read-only. No iniciar nuevos modelos ni optimización sin prioridad operativa. Contextos 128K/256K pendientes.

## 2026-12-05 — cierre provisional RAG nativo
- R14 tokenizer técnico BM25 aplicado, ORA-01552 recuperado; R17 evidencia fallo de continuidad entre páginas sin LLM.
- R18/R19 simulación fragmentación completada: merge4096/6144/8192 reúne términos de V$ROLLSTAT, no desplegado.
- R20 expansión SQL solo lectura: 9 chunks, 7371 chars, 19.7 ms, texto completo observado; start_index cero y solapamientos. Sin reindexación ni extensión implementada.
- Usuario decide congelar RAG nativo y evaluar RAGFlow/Haystack en paralelo. Checkpoint y retorno en CURRENT_STATE.md; no validar nativo como definitivo.

## 2026-12-06 — instalación de candidatos RAG
- VM254 RAGFlow1.0.0 CPU y CT255 Haystack3.5.0/OpenSearch3.10.1 instalados y operativos; ambos usan BGE-M3 TEI CPU compartido.
- API RF permite crear Oracle19c-Test sin configurar LLM (chunk_method rechazado, parse_type/parser_id correctos). Subida dos manuales, duplicados eliminados, procesamiento iniciado. DeepDOC 20.87% del primero tras624s, segundo en cola; sin OOM observado. Avisos NER/sinónimos y worker único registrados.
- Haystack conector huggingface_api validado 1024 dims consulta/documento, smoke test BM25/vector top1 ORA-01552. HS-A nohup iniciado: primer PDF 5778 páginas/7139 chunks, embeddings en curso. No afirmar finalización ni fiabilidad real.
- Usuario decide dejar ambas indexaciones unas horas sin cambios; revisar progreso, luego investigar lentitud RF si persiste. CPU/RAM ampliadas y parsers alternativos solo propuestas. RAG nativo/Gemma preservados. Estado y comandos en CURRENT_STATE.md, prioridades ROADMAP.md.

## 2026-12-06 11:16 CET
- RF-A y HS-A completan ambos manuales: 10248 y 9508 chunks respectivamente. RF suma duraciones8h12m57s; HS segundo PDF3316.4s, tiempo primero pendiente de leer log. VM RF swap2.7GiB; sin cambios de recursos. Siguiente fase recuperación aislada; no declarar ganador.

## Hito 2026-12-06 — biblioteca normalizada y pipeline versionado
44 PDF copiados a CT255 /opt/haystack/library, comparación multiconjunto SHA256 origen/destino sin diferencias; tamaño lógico 229M, físico du170M, 42273 páginas, 97G libres. Originales CT252 y baseline skynet-hs-a conservados. HS-A duración 7478+3316.4s=10794.4s, RF29576.743s, no comparación controlada. RF-A híbrido ORA-01552 no encontrado y V$ROLLSTAT definición sin columnas, 165/146ms. HS-A BM25 top1 ORA-01552 y V$ROLLSTAT parciales, 40/9ms; vector falló ambos top5, 130/44ms. BM25 + SentenceWindowRetriever window_size1 nativo recupera ambos completos 25/8ms, sin reindexar ni LLM. No generalizar dos pruebas. RAGFlow aparcado, VM254 TEI necesaria. Scripts versionados rag/haystack/index-hs-a.py (exacto original), index-hs-multi-v1.py (propuesta no ejecutada), README.md. Multi índice separado skynet-hs-multi-v1, mismos parámetros HS-A, metadatos filename/ product/version/document_type/document_id/sha256/page_count/title, manifiesto y checkpoint por batch. Próximo paso desplegar script en CT255, inventory-only y canary --limit 1, comprobar recuentos, metadatos y estabilidad de IDs, luego lote completo. Tres Solaris unknown; mapeo origen-destino y fechas pendientes. No afirmar lanzamiento hasta salida usuario. Regla permanente: versionar scripts/pipelines y resultados de aceptación en GitHub sin secretos.

## Piloto multi-v1 — dependencia PDF (2026-12-06)
Inventario ejecutado correctamente: 44 PDF, 42273 páginas, manifiesto generado, sin duplicados detectados. Primer piloto Oracle 11.2 backup-recovery-reference E10643-03: 480 páginas, 0 vacías, 584 chunks; avisos PyPDF CFF Type1 por ausencia de fontTools. Piloto interrumpido, checkpoint y OpenSearch count ambos 32. Usuario confirma fonttools==4.69.1 instalado en CT255 venv, pip check sin conflictos, requirements.lock regenerado. Dependencia requerida para nuestro pipeline de extracción de PDFs antiguos; no parche de Haystack. No mezclar fragmentos extraídos antes/después de instalarla. Siguiente paso: comprobar ausencia de indexador activo bajo flock, preservar checkpoint/log anterior y borrar exclusivamente índice experimental skynet-hs-multi-v1 y mover su estado (32 chunks), mantener manifiesto, volver a lanzar --limit 1. Baseline skynet-hs-a intacto. Aún no confirmada extracción sin avisos ni calidad textual, nuevo piloto pendiente. No afirmar reinicio ejecutado.

## Hito 2026-12-06 — piloto multi-v1 completado con fontTools
Usuario confirma borrado exclusivo de índice experimental previo de 32 chunks; baseline skynet-hs-a conserva 9508. Piloto v2 con fonttools==4.69.1: Oracle 11.2 backup-recovery-reference E10643-03, 480 páginas, 0 vacías, 584 chunks (mismo recuento anterior), sin avisos CFF en salida mostrada; duración integral 395.2s, 1.478 chunks/s, recuento esperado y OpenSearch 584/584, documentos 1/44, LIMITED RUN COMPLETED. No demuestra equivalencia textual ni calidad de recuperación. Siguiente paso: verificar checkpoint, metadatos estructurados, búsqueda y SentenceWindowRetriever; luego ejecutar mismo script sin --limit bajo flock/nohup y conservar primer documento; verificar skip y conteos. No alterar baseline ni TEI actual.

Optimización TEI CUDA aprobada para fase futura; detalle ROADMAP.md, no aplicada.

## Hito 2026-12-06 — Haystack migrado a NVMe y TEI GPU adelantado
Usuario decide adelantar TEI GPU para aprovechar jornada, acepta detener Gemma temporalmente. RAGFlow VM254 se conserva, apagar solo tras validar TEI independiente. Host prxsky1: RTX4060Ti 16380MiB, driver620.70.06 CUDA UMD13.5, llama-server15892MiB; RAM187GiB/95 disponible, swap0. ZFS tank-fikwot online 1.52TiB disponibles. Registrado pvesm add zfspool tank-fikwot-rag --pool tank-fikwot/rag --content rootdir --sparse 1 --nodes prxsky1. CT255 migrado con pct move-volume 255 rootfs tank-fikwot-rag --delete 0, rootfs tank-fikwot-rag:subvol-255-disk-0,size=100G, unused0 tank-sata03:subvol-255-disk-0 conservado. Arranque confirmado OpenSearch active running 11:02:48 UTC; índices 584 multi-v1, 9508 HS-A, 3 smoke, todos preservados, yellow por réplica de nodo único. Aviso systemd257 nesting no bloqueante observado, no modificar. Piloto metadata product/version/document_type/document_id/sha256/page_count/title/source_id/page_number/split_id verificados y checkpoint complete true 584. No indexación masiva confirmada. Próximo paso: verificar IP .171 y plantilla, crear CT256 tei en tank-fikwot-rag, Debian13, 8 cores/32GiB/40G, onboot0, unprivileged; GPU dispositivos iguales CT250 /dev/nvidia0,/dev/nvidiactl,/dev/nvidia-uvm,/dev/nvidia-uvm-tools mode0666. Verificar instalación oficial TEI nativa, driver/runtime compatible y equivalencia CPU/GPU antes de cambiar endpoint o apagar VM254. No instalar en host ni alterar Gemma S08-3. PBS no accesible en pvesm status, conservar respaldo SATA por ahora. No eliminar RAGFlow ni disco antiguo sin validación y autorización.
