## 2026-12-26 — WEB01/WEB02: servicio funcional, primer backup y mínimo privilegio PASS

Galería estática operativa, skill aprobada e instalada, copia nocturna confirmada en pool SKYNET. Coordinador PBS global OK; no repetir copias ni reabrir aceptación funcional. Endurecimiento del publicador confirmado, SSH y listado posteriores PASS; revisión de rendimiento y branding de la skill diferida a la siguiente actualización. Ver [aceptación](clean-install/containers/web/ACCEPTANCE-20261225.md) y CURRENT_STATE. Restauración independiente en su proyecto.

## 2026-12-23 — Henry MOBILE01 PASS

Reemparejamiento notifs CT274, push de prueba y respuesta real con teléfono bloqueado/Garmin Fénix 8; autorización humana de borrado de fichero temporal confirmada por export y operador indica aprobación desde Garmin. Smart restaurado y verificado. Evidencia y limitaciones en [Agent](clean-install/containers/agent/README.md) y CURRENT_STATE. No repetir pruebas; autoconocimiento y disciplina independientes. No cambia otros proyectos.

## 2026-12-23 — CLEAN INSTALL: PBS1 ya copia los seis CT, espera de copia final

Logs operador confirman 6/6 TASK OK el 22/12 y el 23/12 (37,67 GiB lógicos el último, 310 s), volúmenes QMD y Chat incluidos, exclusiones previstas correctas. No recrear jobs ni activar el antiguo deshabilitado. Última copia anterior a promoción Knowledge. Por decisión del operador esperar ciclo habitual de la noche 23→24/12 tras trabajo de tarde, verificar copia final e integridad antes del cierre formal; no afirmar restauración ni verificación independiente aún. Ver CURRENT_STATE. No modifica otros proyectos.

## 2026-12-23 — CLEAN INSTALL: cierre acotado y proyectos posteriores

Decisión del operador: último bloque técnico copias verificadas de los seis SKYNET en PBS1 y cierre documentado CI-04/05 con excepciones. No cambiar almacenamiento hasta recuperar Athlon/PBS Gijón; restauración integral/cold boot diferidos, sin afirmar PASS. Cartera independiente: BACKUP & DISASTER RECOVERY (condicionado a Athlon), NETWORK01 (ordenación red), Henry/Open WebUI (fiabilidad antes de INGESTION-AUTO01), SKYNET-IDENTITY01, MEDIA (visión y generación como fases separables propuestas). Consultar la definición vigente en [ROADMAP.md](ROADMAP.md) y CURRENT_STATE.md. No modificar SKYDEV ni retirar servicios. No afecta al resto del registro.


## 2026-12-23 — SKYNET Knowledge: campaña inicial cerrada

[Cierre KNOWLEDGE09](clean-install/containers/knowledge/ACCEPTANCE-20261223.md): corpus productivo 44 fuentes, 122490 registros, 140267 vectores, 0 pendientes; Henry y Open WebUI PASS funcional con eficiencia REVIEW. [Procedimiento maestro](clean-install/containers/knowledge/INGESTION-MASTER.md) obligatorio. [Anexo operativo integral](clean-install/containers/knowledge/INGESTION-EXECUTION.md) consolidado, comandos y gates de ciclo completo. Próximo: revisión de disciplina/eficiencia Henry y Open WebUI antes de INGESTION-AUTO01; ejecución autónoma end-to-end aún pendiente; no repetir conversión, F2, K31 ni promoción. Ver CURRENT_STATE y ROADMAP. No modifica estado de los demás proyectos.

## 2026-12-22 — aceptación funcional de accesos propios Herminio

[POST-ACCESS](clean-install/runbooks/POST-INFRA-ACCESS-20261221.md): lectura desde agente, credenciales nuevas, TLS y diagnóstico real PASS. Sesión reutilizada, origen móvil probable según operador; eficiencia REVIEW. Cerrar acceso lectura, pendiente nueva sesión/autoconocimiento y push/aprobaciones. Próximo NETWORK01 y resto de gates según ROADMAP. No cambia otros proyectos.

---

## 2026-12-22 (cierre sesión 21/12) — SKYNET Andúril: servicios instalados, post-infra y custodia de accesos

[Post-infra y accesos](clean-install/runbooks/POST-INFRA-ACCESS-20261221.md) · [Aceptación Chat](clean-install/containers/chat/ACCEPTANCE-20261221.md) · [Recuperación cifrada](clean-install/runbooks/PRIVATE-RECOVERY-20261221.md). Seis servicios operativos, Chat02 PASS funcional salvo QMD corpus pendiente, NPM HTTPS/usuario normal/Office/visión/web y persistencia de servicio demostrados. Pool y protección/arranque configurados, identidades nuevas SKYNET persistentes y lectura validada en ambos PVE, NPM, IPAM, MikroTik, Git. Respaldo cifrado local verificado y segunda copia en prxovi1 comprobada. CI-04 parcial, NETWORK01 integral, corpus QMD, recuperación integral/arranque real y promoción formal pendientes. No tocar DEV/GPU ni retirar contenedores sin autorización; no repetir credenciales ni instalación. No modifica estado de los demás proyectos.

---

## 2026-12-21 — CLEAN INSTALL: seis LXC construidos

[Recetas de reinstalación y checklist CI-04](clean-install/runbooks/REINSTALL-20261221.md), [CHAT01 G9](clean-install/containers/chat/README.md), [AGENT](clean-install/containers/agent/README.md), [MEDIA](clean-install/containers/media/README.md). Inference, Knowledge, Office, Agent, Media y Chat construidos; pruebas de componente e integraciones con limitaciones documentadas. Aceptación global, backup/restore, DNS/hosts de toda la infraestructura y promoción pendientes. Scripts reconstruidos a partir de evidencia: comprobación sintáctica, no reinstalación nueva validada. Mantener SKYDEV operativo, ningún cambio en GPU. No modifica estado de los demás proyectos.

---

## 2026-12-21 — CLEAN INSTALL: SKY-NET01 cerrado

[Estado e inventario vigente](clean-install/SKY-NET01-CLOSURE-20261221.md). SKYDEV funcional en pruebas, CT273 Knowledge independiente, NAS separado y hosts comunes. SKYNET CT270/271 construidos, CT272 pre-GPU; Agent/Chat/Media pendientes. No promoción ni retirada de DEV. Siguiente validación CT272 con ventana autorizada. Git conserva documentación y recetas, no instancias.

---

## 2026-12-20 — CLEAN INSTALL: Knowledge y Office en paralelo

CT270 Knowledge construido, piloto QMD 308 secciones review-only sin promoción; campaña MinerU nocturna preparada, comprobar estado vivo. CT271 Office construido y validado local/LAN/reboot (OFFICE_READY_OK, 23:51 CET), [receta](clean-install/containers/office/README.md); CT260 conservado. CI-04 integración y backup/restore pendientes. Próxima pieza por decisión del operador; conservar GPU/servicios actuales. Ver CURRENT_STATE y [entrada CI](clean-install/README.md).

---

## 2026-12-20 — Clean install: primer LXC Knowledge
Operador solicita comenzar por Knowledge. [Receta](clean-install/containers/knowledge/README.md) documentada, preflight pendiente. No cambios de infraestructura ni de otros proyectos.

---

## 2026-12-20 — Skynet: CLEAN INSTALL en diseño
Prioridad Skynet: consolidación y construcción reproducible, no experimentación general. [Entrada operativa](clean-install/README.md) y CURRENT_STATE/ROADMAP vigentes. MARK I estable v2.3.0; MARK III fase futura; Jarvis y TTS diferidos. Primera acción inventario CI-01, sin cambios. No modifica estado de otros proyectos.

---

## 2026-12-08 — Skynet: estado vigente y próximos hitos

Entorno de trabajo: proyecto Coding Skynet en VM 258 `codex-agent` (Debian 13, usuario sin privilegios de administrador), conectado por SSH. GitHub `Pikatchupi/Skynet` validado en lectura y escritura mediante clave dedicada. Acceso SSH a CT255 validado con una segunda clave y la cuenta `codex`. El propietario puede revocar futuras conexiones retirando la clave de `authorized_keys` en CT255. Queda pendiente comprobar la revocación y reconexión bajo demanda, y contrastar la huella del servidor por un canal independiente antes de persistirla. Los resultados experimentales se guardan bajo el directorio privado de la cuenta en CT255.

AR04 dispone de un replay reproducible para comprobar el presupuesto previo y resolver citas desde los metadatos, y de una abstención verificada en vivo para `missing_exact`. Siguiente paso: integrar presupuesto y citas en el ciclo experimental, validar objetivos múltiples y comprobar coherencia entre el diagnóstico y el SQL. Véanse los checkpoints de [AR03](rag/agent/benchmark/CHECKPOINT-20261208-AR03.md) y [AR04](rag/agent/benchmark/CHECKPOINT-20261208-AR04.md).

El piloto multiobjetivo probó el lote nativo, el presupuesto, la evidencia parcial y la coherencia de dos consultas Oracle. Pendiente el planificador desde preguntas naturales y la comprobación de cobertura. AR01 queda calificado sobre los 45 turnos originales: 18 PASS, 22 PARTIAL y 5 CRITICAL. La exportación de CT257 usó una clave limitada a servir el TAR de la ejecución, sin acceso de shell. [Piloto](rag/agent/benchmark/CHECKPOINT-20261208-AR04-MULTI.md) · [Evaluación AR01](rag/agent/benchmark/AR01-SEMANTIC-REVIEW.md)

SKY-01/SKY-08: benchmark inicial 1020/1020 terminado, Gemma seleccionada como base; AR01 40 escenarios/45 turnos ejecutados, calificación semántica final pendiente. SKY-13: Gemma servicio habitual restaurado y operativo, no tratar restauración como pendiente activo sin nueva evidencia. SKY-10: Hermes DBA/Sysadmin pendiente tras fiabilidad, con regresión obligatoria de protocolo/razonamiento/herramientas y seguimiento, ver checkpoint AR03. SKY-09: Qwen4 fase3.0 laboratorio aislado posterior, no descargado. SKY-11: rendimiento posterior. LAB01: auditoría NAS/homelab solo lectura futura; SKYNET-SELF: autoauditoría supervisada futura. Principio 0: ver AGENTS.md. AR03-E: primer multiturno validado en transporte; pendientes los casos restantes. AR04: controlar presupuesto de contexto y verificar suficiencia y citas con metadatos. Consultar CURRENT_STATE.md, ROADMAP.md y rag/agent/benchmark/CHECKPOINT-20261208-AR03.md. No modificar estado de otros proyectos sin evidencia nueva.

---

# Registro central de proyectos personales
Actualizado 2026-12-02. Estados basados en confirmaciones del usuario y pruebas disponibles; verificar detalles no registrados antes de actuar.

| ID | Proyecto/tarea | Estado | Siguiente acción |
|---|---|---|---|
| INF-01 | Wildcard ACME-DNS / NPM | COMPLETADO 2026-12-01, confirmado por usuario 2026-12-02 | Ninguna. No reabrir. Detalles técnicos finales no verificados en este registro. |
| SKY-01 | Benchmark fiabilidad | EN CURSO | Consultar CURRENT_STATE.md; 1020 ejecuciones lanzadas. |
| SKY-02 | Hermes + API Proxmox | COMPLETADO | Ninguna. |
| SKY-03 | Nomenclatura servidores | COMPLETADO 2026-12-01 | Ninguna. |
| SKY-04 | Actualizar Open WebUI/Ollama | APLAZADO/CERRADO POR AHORA | No presentar como pendiente activo. |
| SKY-05 | Splash y avatar | COMPLETADO 2026-12-02 | Mejoras visuales opcionales futuras. |
| SKY-06 | Imágenes y vídeo local | FUTURO | Después de fiabilidad DBA/Sysadmin. |
| PBS-01 | Flag suspensión nocturna | COMPLETADO 2026-12-02 | Mecanismo validado. |
| PBS-02 | Reactivar ciclo nocturno PBS | PENDIENTE CONDICIONAL | Retirar flag tras benchmark; ver CURRENT_STATE.md. |
| PASS-01 | KeePass + SFTPGo WebDAV | COMPLETADO, confirmado 2026-12-02 | Ninguna tarea técnica pendiente. |
| HA-01 | Enchufes medidores locales | PRIMER ENCHUFE FUNCIONANDO | Cuatro adicionales previstos para 2026-12-03; decidir ubicación e instalar. |
| SKY-07 | Publicación upstream MCP Windows | APLAZADO | Prioridad muy baja, no abordar ahora. |

No incluir tareas completadas o aplazadas en listas de pendientes activos. Las comprobaciones de cierre no equivalen a reimplementar una tarea. No incluir trabajo corporativo ni secretos en este repositorio personal. Añadir proyectos conforme se trabajen.

## Desglose de pendientes y mejoras — 2026-12-02
Prioridades propuestas, no compromiso de ejecución. Estados de KeePass, HA y concurrencia PBS reconciliados con confirmaciones del usuario del 2026-12-02.
| ID | Tarea | Estado |
|---|---|---|
| SKY-08 | Analizar benchmark, errores, selección y holdout finalistas | Pendiente tras ejecución |
| SKY-09 | Evaluar nuevos candidatos, incluido MiMo-V2.6-Distill-Qwen-9B Q8_0 (sin descargar) | Pendiente tras benchmark |
| SKY-10 | Validar Hermes DBA/Sysadmin y tareas largas encadenadas | Pendiente tras fiabilidad |
| SKY-11 | Optimizar velocidad, VRAM, consumo; MTP/DFlash | Fase posterior |
| SKY-12 | Seleccionar configuraciones definitivas | Fase posterior |
| SKY-13 | Restaurar servicio habitual de inferencia | Pendiente tras benchmark |
| PBS-03 | Limitar concurrencia manual durante transición de apagado | IMPLEMENTADO 2026-12-01; solo queda comprobar y cerrar, no reimplementar |
| PASS-02 | Validar Windows y Android WebDAV | COMPLETADO, confirmado 2026-12-02 |
| PASS-03 | Organizar base de datos personal KeePass | Pendiente de organización por el usuario; no requiere cambios de infraestructura |
| HA-02 | Integrar medidores locales en Home Assistant | Primer enchufe integrado y funcionando; repetir con cuatro nuevos cuando lleguen |
| VIS-01 | Interpolación splash a 24 FPS | Opcional, baja |
| VIS-02 | Personalizar login y nombre visible SKYNET | Opcional, verificar estado |
| VIS-03 | Transición animada splash-avatar | Opcional, baja |
| VIS-04 | LXC ComfyUI, generación local de imágenes/vídeo y ratón eléctrico cinematográfico | Futuro, tras fiabilidad |
| MCP-01 | Explorar acceso MCP remoto de administración | Futuro |
| MEM-01 | Hermes consulta memoria técnica GitHub | Futuro |

## JARVIS / MiniSKYNET — audio y asistente de voz local
Actualizado 2026-12-02 según usuario. Dos líneas independientes, sin interferir con benchmark GPU.
| ID | Tarea | Estado |
|---|---|---|
| JAR-01 | Afinar hardware de audio | Primer micrófono funciona pero volumen bajo; causa no determinada. Revisar ganancia, comparar otros micros disponibles. Altavoz actual podría servir, preferencia solución integrada y compacta. Probar material existente antes de comprar. |
| JAR-02 | Orejas y voz de JARVIS | Consolidar reconocimiento local, activación por palabra, síntesis de voz local (Piper candidato ya probado según conversación), buscar voz estilo JARVIS, medir latencia en N150 y validar conversación continua. |
| JAR-03 | Integración de voz con Home Assistant | Pendiente, puede avanzar independientemente del agente complejo. |
| JAR-04 | Integración de voz con Hermes/Skynet | Dependiente de agente funcional y fiable. |
No dar por decididos componentes de audio definitivos ni atribuir volumen bajo a ganancia sin prueba.

Inventario adicional JAR-01 (confirmado usuario 2026-12-02): micrófono de cañón en Gijón, interfaz Behringer y otros micrófonos disponibles. Modelos exactos no confirmados. Comparar hardware existente, ganancia, ruido, directividad, distancia de reconocimiento y requisitos de alimentación antes de comprar o decidir montaje definitivo.

Inventario audio adicional JAR-01: varios altavoces USB, incluido uno pequeño ya visto; buscar entre material existente. Objetivo de montaje: integrar audio JARVIS en caja del NAS. JAR-05 (opcional, tras seleccionar hardware): diseñar e imprimir cubierta 3D a medida para integración estética de altavoz/micrófono y cableado, preservar ventilación, reducir vibraciones, ruido de discos/ventiladores y eco acústico. Sin compras ni diseño definitivo hasta probar componentes.

## Domótica — tareas rápidas adicionales (2026-12-02)
| ID | Tarea | Estado |
|---|---|---|
| HA-03 | Incorporar a Home Assistant otro Tasmota de las luces ambientales del salón | Pendiente; tarea rápida para ratos muertos. |
| HA-04 | Incorporar a Home Assistant los Tasmota de las impresoras 3D | Pendiente; tarea rápida para ratos muertos. Número de dispositivos no confirmado. |
Independientes del benchmark y de la disponibilidad de Hermes. No confundir con los cuatro enchufes medidores pendientes de llegada.

| HA-05 | WiFi IoT dedicada (2,4 GHz), estudiar VLAN y firewall MikroTik, acceso controlado HA/MQTT | APLAZADO, prioridad baja: para cuando no haya tareas más importantes. No condiciona instalación de nuevos enchufes. |

## Monitorización energética del laboratorio
| ID | Tarea | Estado |
|---|---|---|
| HA-06 | Medir consumo real y coste eléctrico del laboratorio con HA/Tasmota | Pendiente. Equipos candidatos: Skynet, resto de mesa (portátil, pantalla, luces), PBS1, NAS, dos impresoras 3D y tercera casi terminada. Distribución de enchufes provisional. |
| SKY-14 | Medir consumo de Skynet en reposo, inferencia y benchmark; kWh por tarea, tokens/Wh y coste por hora | Medidor instalado; mediciones en curso. Comparar perfiles sin alterar benchmark de fiabilidad vigente; eficiencia después de fiabilidad. Usar precio real del kWh. |
Evitar cortes accidentales en servidores y verificar potencia/corriente de arranque admisible del enchufe. No interrumpir benchmark activo para instalar medidor. No confundir estimaciones de potencia con mediciones reales.

## Objetivo funcional principal de Skynet — DBA proactivo (2026-12-02)
El usuario busca aprender IA local y reducir el trabajo repetitivo de vigilancia DBA/Sysadmin, no simplemente sustituir una suscripción comercial. Prioridad: anticipar fallos y señalar evidencias útiles. Casos de aceptación futuros dependientes de Hermes fiable: revisión y comparación AWR, alert logs y errores recurrentes, tendencias tablespaces/almacenamiento, comprobación backups, correlación esperas/sesiones/SQL/recursos SO y red, recopilación de evidencias de incidencias e informes priorizados. Propuesta de arquitectura: extracción y cálculos deterministas con SQL/scripts, métricas e históricos; agente para interpretación y correlación con evidencias, acceso inicialmente solo lectura, distinguir hipótesis de hechos, no ejecutar cambios sin autorización. Verificar permisos y licencias AWR/Diagnostics Pack cuando corresponda. No introducir datos corporativos sensibles en GitHub ni servicios externos sin autorización. Estos casos son objetivos futuros, no capacidades ya validadas. No interrumpir benchmark actual.

## Objetivos fundacionales de Skynet — aclaración explícita del usuario (2026-12-02)
Son DOS objetivos complementarios, no un cambio de estrategia:
1. Chat técnico preciso y fiable, capaz de dar respuestas a problemas técnicos reales. Priorizar exactitud, evidencia, reconocer incertidumbre y no inventar información; conocimientos DBA/Sysadmin y resolución de problemas.
2. Agente fiable que sepa hacer comprobaciones, monitorización y análisis. Aplicación inicial DBA/Sysadmin: AWR, logs, métricas, tendencias y detección de anomalías. El alcance adicional se decidirá después, según resultados y necesidades del usuario; no presuponer administración autónoma ni ampliar objetivos sin acuerdo. Confirmado explícitamente por el usuario.
Ambos son objetivos originales. El benchmark actual es un medio para lograrlos, no el objetivo final. Los enfoques técnicos anteriores han tenido problemas; no presentar los objetivos originales como una nueva estrategia. No alterar la ejecución en curso.

## Branding: saludo personalizado (2026-12-02)
COMPLETADO: `Hello, Human.` mediante /opt/skynet-branding/loader.js en CT252, desplegado en static/loader.js y frontend/static/loader.js de Open WebUI; frontend/index.html referencia loader.js?v=skynet5 para invalidar caché. Usuario confirma funcionamiento. Regla actual cubre Hello/Hola y nombre de la cuenta actual; no es universal para otros nombres/idiomas. Español no verificado visualmente de forma separada. Splash/avatar conservados, sin reinicio. No volver a listar saludo como pendiente.

Actualización 2026-12-03: usuario confirma que Skynet YA tiene instalado un monitor de consumo. No presentar instalación del medidor de Skynet como pendiente. Siguiente paso: consultar mediciones existentes en HA y configurar coste eléctrico con tarifa real; entidad y tarifa aún por verificar.

## Cierre de sesión 2026-12-03 madrugada
HA: Skynet Sonoff S60 Tasmota 16.0.0, ENERGY Total y Power configurados en panel Energy como dispositivo individual y conexión de red parcial (solo equipos medidos, no vivienda completa). Precio estático introducido 0.1796 EUR/kWh; factura energía 0.141216 antes de impuestos, impuesto eléctrico 5.1126963%, IVA 21%. Summary visible con 0.15 kWh y coste 0.00 EUR aún pendiente de validación estadística; potencia observada 145–160 W durante benchmark. No instalar HACS/Powercalc ni helpers por ahora. Al ampliar medidores evitar doble contabilización. Pendiente comprobar costes acumulados. Benchmark último control 80/1020, Qwen Precise activo, sin failure.txt; no intervenir. PBS sigue suspendido hasta finalizar. Branding: broma temporal en CT252 con alias bromaon/bromaoff; restaurar interfaz normal cuando termine la broma, no confundir con funcionalidad de autenticación. No se ha confirmado ejecución de bromaoff. Los scripts restauran versiones completas del loader, revisar si cambia branding.

## Actualización Skynet 2026-12-03 (prevalece sobre estados anteriores)
SKY-01: screening nocturno COMPLETADO, 1020/1020; Gemma CPU MoE 120/120 contenido, cero críticos. SKY-08: comparativa completada; holdout GPT-OSS 282/300; holdout Gemma pendiente. SKY-11: EN CURSO aceleración Gemma, baseline 14.83 t/s, S01 comando entregado, ejecución pendiente confirmar. SKY-09: otros modelos aparcados temporalmente. SKY-10: competencia técnica y agentes reales pendientes, no probados aún. SKY-13/PBS-02: verificar restauración servicio y flag PBS, no confirmada. Fuente y próximo paso exacto: CURRENT_STATE.md. No repetir benchmark ni corregir Markdown sin necesidad real.

## Estrategia Skynet 2026-12-03
SKY-11 sigue prioridad inmediata: Gemma primero hasta uso real. SKY-09 investigación permanente nocturna de modelos existentes y futuros después de puesta en marcha, mismo roadbook, progresiva. Nuevo pendiente condicionado: diseñar runner nocturno con coordinación PBS, exclusión GPU, restauración y comprobación del servicio operativo ante éxito o fallo. No implementado. No desviar S01.

## Actualización 2026-12-05 — RAG Skynet
| ID | Tarea | Estado | Siguiente acción |
|---|---|---|---|
| SKY-15 | RAG nativo Open WebUI | APARCADO / baseline parcial R20 | Retomar solo si se decide; checkpoint completo CURRENT_STATE.md |
| SKY-16 | Evaluación motor RAG especializado | ACTIVO, no instalado | Inventario Proxmox, verificar RAGFlow estable y requisitos; pruebas aisladas, Haystack segundo candidato |
No repetir R14–R20 ni reindexar biblioteca por defecto. Gemma preservada; validación agente depende de RAG fiable. Esta prioridad prevalece sobre pendientes RAG anteriores.

## Actualización 2026-12-06 — cierre madrugada Skynet
| ID | Tarea | Estado | Siguiente acción |
|---|---|---|---|
| SKY-15 | Open WebUI RAG R20 | APARCADO / baseline parcial | No repetir ni modificar por defecto |
| SKY-16 | Motor RAG especializado | ACTIVO: RAGFlow VM254 y Haystack CT255 instalados | Verificar indexaciones RF-A/HS-A en curso; benchmark aislado |
| SKY-17 | Comparar recuperación real y elegir motor | PENDIENTE tras indexación | Exactitud técnica, tablas multipágina, citas, versiones, bilingüe, evidencia ausente |
| SKY-18 | Integración RAG ganador con Gemma/Hermes | PENDIENTE tras fiabilidad | Validar API y tareas reales read-only |
Gemma S08-3 benchmark contenido/velocidad completado; no reabrir sin evidencia. Qwen4/Strata y nuevos modelos después de RAG fiable. No aumentar recursos ni cambiar parsers durante indexación actual. CURRENT_STATE.md y ROADMAP.md prevalecen.

## Actualización 2026-12-06 11:16 CET
SKY-16: instalaciones e indexaciones RF-A/HS-A COMPLETADAS; SKY-17 ACTIVO: benchmark recuperación aislada sin LLM, no reindexar. SKY-18 pendiente tras selección. Ver CURRENT_STATE.md.

## Hito 2026-12-06 — biblioteca normalizada y pipeline versionado
44 PDF copiados a CT255 /opt/haystack/library, comparación multiconjunto SHA256 origen/destino sin diferencias; tamaño lógico 229M, físico du170M, 42273 páginas, 97G libres. Originales CT252 y baseline skynet-hs-a conservados. HS-A duración 7478+3316.4s=10794.4s, RF29576.743s, no comparación controlada. RF-A híbrido ORA-01552 no encontrado y V$ROLLSTAT definición sin columnas, 165/146ms. HS-A BM25 top1 ORA-01552 y V$ROLLSTAT parciales, 40/9ms; vector falló ambos top5, 130/44ms. BM25 + SentenceWindowRetriever window_size1 nativo recupera ambos completos 25/8ms, sin reindexar ni LLM. No generalizar dos pruebas. RAGFlow aparcado, VM254 TEI necesaria. Scripts versionados rag/haystack/index-hs-a.py (exacto original), index-hs-multi-v1.py (propuesta no ejecutada), README.md. Multi índice separado skynet-hs-multi-v1, mismos parámetros HS-A, metadatos filename/ product/version/document_type/document_id/sha256/page_count/title, manifiesto y checkpoint por batch. Próximo paso desplegar script en CT255, inventory-only y canary --limit 1, comprobar recuentos, metadatos y estabilidad de IDs, luego lote completo. Tres Solaris unknown; mapeo origen-destino y fechas pendientes. No afirmar lanzamiento hasta salida usuario. Regla permanente: versionar scripts/pipelines y resultados de aceptación en GitHub sin secretos.

## Hito 2026-12-06 — piloto multi-v1 completado con fontTools
Usuario confirma borrado exclusivo de índice experimental previo de 32 chunks; baseline skynet-hs-a conserva 9508. Piloto v2 con fonttools==4.69.1: Oracle 11.2 backup-recovery-reference E10643-03, 480 páginas, 0 vacías, 584 chunks (mismo recuento anterior), sin avisos CFF en salida mostrada; duración integral 395.2s, 1.478 chunks/s, recuento esperado y OpenSearch 584/584, documentos 1/44, LIMITED RUN COMPLETED. No demuestra equivalencia textual ni calidad de recuperación. Siguiente paso: verificar checkpoint, metadatos estructurados, búsqueda y SentenceWindowRetriever; luego ejecutar mismo script sin --limit bajo flock/nohup y conservar primer documento; verificar skip y conteos. No alterar baseline ni TEI actual.

## Optimización futura — TEI CUDA e indexación masiva (acordado 2026-12-06)
Prioridad posterior a fiabilidad RAG y selección de Haystack, no ejecutar ahora. Estudiar TEI independiente de RAGFlow, preferentemente LXC nativo si viable; conservar BGE-M3, pesos/tokenizer/pooling/normalización/dimensión y configuración, verificar versiones y soporte CUDA/Ada RTX4060Ti 16GB, no asumir compatibilidad de imagen/binarios o precisión. Modo habitual TEI CPU + Gemma GPU. Modo masivo opcional: exclusión GPU/PBS/trabajos activos, detener llama.cpp liberando VRAM, arrancar TEI GPU, comprobar salud y equivalencia CPU/GPU (vectores, similitud y ranking/holdout), indexar pendientes con checkpoints, detener TEI GPU, restaurar TEI CPU y Gemma S08-3 incluso ante fallo, verificar servicio. Medir throughput integral, energía/1000 fragmentos, memoria y calidad; comparar CPU 8/16/24 hilos, GPU precisiones soportadas y batches. No mezclar vectores sin validación; mantener rollback. No migrar, asignar GPU ni apagar VM254 durante indexación actual. Esta es propuesta aprobada para roadmap, no implementación ni prueba de compatibilidad local.

## Hito 2026-12-06 — Haystack migrado a NVMe y TEI GPU adelantado
Usuario decide adelantar TEI GPU para aprovechar jornada, acepta detener Gemma temporalmente. RAGFlow VM254 se conserva, apagar solo tras validar TEI independiente. Host prxsky1: RTX4060Ti 16380MiB, driver620.70.06 CUDA UMD13.5, llama-server15892MiB; RAM187GiB/95 disponible, swap0. ZFS tank-fikwot online 1.52TiB disponibles. Registrado pvesm add zfspool tank-fikwot-rag --pool tank-fikwot/rag --content rootdir --sparse 1 --nodes prxsky1. CT255 migrado con pct move-volume 255 rootfs tank-fikwot-rag --delete 0, rootfs tank-fikwot-rag:subvol-255-disk-0,size=100G, unused0 tank-sata03:subvol-255-disk-0 conservado. Arranque confirmado OpenSearch active running 11:02:48 UTC; índices 584 multi-v1, 9508 HS-A, 3 smoke, todos preservados, yellow por réplica de nodo único. Aviso systemd257 nesting no bloqueante observado, no modificar. Piloto metadata product/version/document_type/document_id/sha256/page_count/title/source_id/page_number/split_id verificados y checkpoint complete true 584. No indexación masiva confirmada. Próximo paso: verificar IP .171 y plantilla, crear CT256 tei en tank-fikwot-rag, Debian13, 8 cores/32GiB/40G, onboot0, unprivileged; GPU dispositivos iguales CT250 /dev/nvidia0,/dev/nvidiactl,/dev/nvidia-uvm,/dev/nvidia-uvm-tools mode0666. Verificar instalación oficial TEI nativa, driver/runtime compatible y equivalencia CPU/GPU antes de cambiar endpoint o apagar VM254. No instalar en host ni alterar Gemma S08-3. PBS no accesible en pvesm status, conservar respaldo SATA por ahora. No eliminar RAGFlow ni disco antiguo sin validación y autorización.


## Hito 2026-12-06 — TEI GPU validado e indexación multi-v1 iniciada
CT256 reconstruido Debian12 (sin volumen duplicado), 8 cores/32GiB/40G NVMe tank-fikwot-rag, IP .171, unprivileged/onboot0. Driver userspace 620.70.06 coincidente host, nvidia-smi copiado manualmente desde host a /usr/local/bin (actualizar coordinadamente); paquete dummy evitado. CUDA mínimo 16 paquetes, nvcc12.9.86, GCC12.2, CUDA_HOME /usr/local/cuda-12.9, ldconfig configurado. TEI v1.8.2 nativo candle-cuda SM89, commit d7af1fcc509902d8cc66cebf5a61c5e8e000e442, /opt/tei/bin/text-embeddings-router. Modelo original CPU copiado a /opt/tei/models/bge-m3, pesos SHA256 b5e0ce3470abf5ef3831aa1bd5553b486803e83251590ab7ff35a117cf6aad38 coincidente. Gemma llama-server-gemma-optimized.service CT250 detenido temporalmente, no deshabilitado. TEI tei-gpu.service activo, no habilitar arranque automático por conflicto GPU; FP16 CLS 8192 max input, 16384 batch tokens, 8 batch requests, 32 client batch, 512 concurrent, 8 tokenizer workers, auto_truncate false (CPU true), CPU FP32. GPU .171:6380, CPU .169:6380. Validación 8 consultas cortas cos min .99998301, 7.90x; 64 chunks reales media303 palabras, batch8, CPU40.856s/1.57 chunks/s, GPU0.660s/97.01 chunks/s, 61.93x, cos min .99992498 media .99998351 max .99999072, 64/64 >.999. Ranking exacto por coseno sobre 584 vectores CPU: 10/10 TOP1, conjuntos TOP5 y TOP10 coinciden, no demuestra orden interno ni equivalencia universal ni calidad sobre nuevo índice GPU. Aceptación preliminar para continuar conservando piloto CPU. Script rag/haystack/index-hs-multi-v1.py TEI_URL parametrizado con CPU default, commit b3b59b9e8739126c9b9f612f203683b049169773, despliegue CT255 confirmado. Lanzamiento GPU bajo nohup/flock, log /opt/haystack/hs-multi-v1-gpu-*.log, 44 PDFs/42273 páginas, piloto 584 preservado, baseline HS-A 9508 intacto antes del lanzamiento. Usuario confirma indexación activa: un PDF 452 chunks completado en 17.2s (26.28 chunks/s integral), siguiente oracle-db_11.2_reference_E40402-18.pdf extracción hasta 1100 páginas. GPU muestras 1306MiB/59–63W/0–9%/33–35.47C; muestreo no prueba saturación. No optimizar ni interrumpir. Siguiente paso: verificar fin, checkpoint 44/44 y recuento OpenSearch, benchmark recuperación multidisciplinar real. Restaurar Gemma tras parar TEI GPU; preservar TEI CPU hasta disponer alternativa funcional, RAGFlow VM254 no borrar. Pendientes limpieza tras validación: antiguo unused0 SATA CT255 (PBS no accesible anteriormente, verificar backup/autorización), /tmp/rag-corpus y hashes origen/destino tras preservar manifiesto, artefactos compilación TEI, estados/logs redundantes previa identificación. No borrar evidencias ni modelos activos. Diseñar modo CPU independiente y coordinación GPU/PBS/restore posteriormente. Este hito sustituye instrucciones anteriores de instalación y lanzamiento pendientes.


## Hito 2026-12-06 — indexación multi-v1 completa y principio de selección tecnológica
Usuario confirma salida final INDEXING COMPLETED: 44/44 PDFs, manifiesto 42273 páginas, Expected chunks 50282 y OpenSearch count 50282. Último documento 894 páginas, 0 vacías, 146 chunks, 22.1s. Duración integral global aún no medida; no presentar proyección de 29.62 min como tiempo real. Indexación completa, no repetir. Siguiente paso: verificar checkpoint/manifest/índices, duración real, benchmark de recuperación multidisciplinar (BM25, vector, híbrido y ventanas nativas, versiones, citas y ausencia de evidencia); conservar HS-A y piloto CPU. TEI GPU sigue activo hasta decidir transición, Gemma detenida temporalmente; mantener CPU TEI VM254 hasta alternativa independiente validada. Limpieza y restauración pendientes según hito anterior.
Decisión metodológica explícita del usuario: ninguna herramienta tiene permanencia garantizada por elección histórica. Tras validar recuperación y Gemma+RAG, evaluar interfaz Open WebUI frente a alternativas mediante requisitos, documentación oficial/GitHub, casos reales, instalaciones aisladas y pruebas equivalentes. Después aplicar misma metodología a agentes, Hermes baseline no ganador por defecto; OpenClaw, Agent Zero y OpenBot (identidad exacta por aclarar) solo candidatos exploratorios, lista abierta. Priorizar fiabilidad técnica DBA/Sysadmin, integración local, herramientas, memoria, MCP/API/SSH, monitorización, permisos, trazabilidad y recuperación de errores. Estética retro secundaria. No instalar ni sustituir componentes antes de aceptación; estabilidad operativa, libertad tecnológica. Aplicable también a motores de inferencia, modelos, embeddings y RAG. No reabrir pruebas completadas sin nueva evidencia. Domótica Gijón independiente es idea discutida, no instalación confirmada.


## 2026-12-06 — auditoría documental completa (solo lectura)
44 PDFs/42273 páginas, 344.37 s, 41 OK y 3 REVIEW (únicamente Solaris unknown). Todos los hashes, páginas y recuentos por nombre/hash/producto/versión concuerdan con manifiesto y checkpoint; 50282 chunks. Los 41 sin alertas contienen 49996 chunks, conservar. PyPDF 7.2.0 y Poppler 25.03.0 -layout: mismos recuentos de páginas vacías, cero páginas sospechosas en esos 41 según umbrales heurísticos. Oracle19c errores 2016962 vs 2016959 palabras; Reference 706236 ambas. No equivale a certificación de contenido de cada chunk ni de tablas. Solaris antiguos: 817-0403-19 300 páginas 27425/81479 palabras, 281 sospechosas, 66 chunks; E29492-03 436 páginas 34482/121864, 402 sospechosas, 74 chunks; 816-4554-22 894 páginas 69940/259782, 823 sospechosas, 146 chunks. PyPDF plain/layout concatenan palabras, Poppler default/layout recuperan espacios; default elimina guiones técnicos en OSB p100, layout conserva guiones y columnas pero no une identificadores partidos. Decisión explícita: mantener ambos extractores y seleccionar por documento mediante auditoría previa, no imponer universal ni reindexar 41 sin evidencia. Gestor futuro debe incorporar control de calidad, extractor/versión/modo, revisión de discrepancias y verificación posterior. Próximo paso: generar y validar reemplazos para 3 PDFs con Poppler layout, preservar resto, verificar página y metadatos, preparar sustitución segura con rollback y reconciliar manifiesto/checkpoint; no se ha modificado índice. Después benchmark recuperación. No prolongar comparación de extractores ahora. Versiones Solaris 10 a corroborar con fuente oficial antes de renombrar; edición original preservada.


## 2026-12-06 — reparación selectiva Solaris ejecutada y reconciliada
Poppler 25.03.0 -layout sin normalizar generó 6710 chunks (medias 75–85 palabras reales); normalización horizontal `[ \\t]+` a un espacio, preservando saltos de línea/página y guiones, dio 320/476/1018 =1814 chunks (medias305.4/307.2/306.2). Puede reducir separación visual de columnas; validar recuperación. Staging skynet-hs-solaris-repair creado con TEI GPU FP16 BGE-M3, 1814 embeddings finitos no nulos dimensión1024, 61.65s. BM25 filtrado sobre tres manuales: UFS TOP1 procedimiento legible, shells TOP1 tabla 4-15, IP local TOP1 referencia pertinente y TOP2/3 contexto, procedimiento completo no demostrado. Sustitución confirmada por usuario: SOLARIS REPAIR COMPLETED, 49996 originales preservados, 286 retirados por IDs, 1814 incorporados y verificados contra staging antes de borrado, OpenSearch=checkpoint=51810. Rollback /opt/haystack/hs-solaris-repair-rollback.json contiene estado anterior y 286 originales con embeddings, IDs nuevos; staging aún pendiente de limpieza. Nombres y versión unknown deliberadamente conservados, manifiesto sin cambios; metadatos extractor poppler, extractor_version 25.03.0, extractor_mode layout, normalization horizontal-whitespace en nuevos chunks y checkpoint. No afirmar certificación exhaustiva de recuperación. Próximo: verificar integridad de reemplazos en índice final y prueba BM25 allí, corregir clasificación Solaris con fuente oficial y coherencia de nombres/manifiesto/state (no renombrar sin verificar), conservar rollback hasta cierre, limpiar staging cuando validado. Versionar procedimiento reproducible y selección de extractor por documento en gestor futuro, no ejecutar indexador original para reconstruir Solaris sin adaptar política. Después benchmark HS01–06; no repetir auditoría ni indexación de los 41. TEI GPU activo última comprobación, Gemma aún pendiente de restauración.
