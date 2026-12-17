# SKYNET CLEAN-INSTALL-DESIGN01 — borrador de arquitectura
Fecha: 2026-12-17. Estado: BORRADOR DE DEBATE; conformidades provisionales, NO autorización de ejecución. Infraestructura intacta. Revisar y completar antes de desplegar.

## 1. Fuentes y reglas
- [Guía maestra](SKYNET-CLEAN-INSTALL-MASTER-20261217.md)
- [EFFICIENCY01](SKY-HERMES-EFFICIENCY01-20261217.md): cerrado funcionalmente; no repetir benchmarks ni reintroducir descartes.
- [INSTALL01-D](HERMES-INSTALL01D-TARGET-ARCH-20261217.md): propuesta histórica de siete LXC; recetas superseded por ADA02/EFFICIENCY01 cuando corresponda.
- GitHub fuente de verdad; herramientas mantenidas y mecanismos nativos; no reinventar motores, no copiar entornos experimentales ni secretos. Distinguir decisión aprobada, candidato y evidencia pendiente. Este borrador no sustituye contratos vigentes.

## 2. Topología candidata: seis LXC
| LXC | Servicios | Origen | Estado |
|---|---|---|---|
| skynet-inference | Basalt ADA02, Qwen4 NVFP4, DFlash2, API | CT250 | Conforme provisional |
| skynet-agent | Hermes 1.0.5, DonSeTch stdio nativo + HTTP, BladeBro, Chromium | CT251 + CT259 | Agrupación conforme; convivencia por validar |
| skynet-knowledge | MinerU Advanced, QMD MCP, embeddings y reranker nativos | CT255 + CT251 | Candidato; completar diseño |
| skynet-chat | Open WebUI, plugin Vision Bridge, perfiles y branding | CT257 | Conforme provisional |
| skynet-media | llama.cpp + LFM CPU; expansión futura imagen/vídeo | CT253 | Conforme provisional; sustituye nombre vision |
| skynet-office | Open Terminal, LibreOffice, Poppler, Python ofimático | CT260 | Candidato; revisar aislamiento y duplicidades Hermes |
IDs, IP, recursos y nombres DNS definitivos pendientes. No añadir LXC de búsqueda salvo que falle convivencia DonSeTch. Un binario común, procesos stdio supervisado y HTTP independientes; verificar cachés, locks, navegador, permisos, concurrencia, tokens y reinicios. No adaptador remoto propio. QMD indexación nativa completa y auditoría de consumidores antes de retirar TEI. Excluir SearXNG, Forage, Haystack, Hayhooks, OpenSearch, RAGFlow, verifier y variantes descartadas según EFFICIENCY01; no retirar nada todavía.

## 3. Modos de operación (criterio conforme provisional)
GPU única RTX4060Ti 16GB, uso intensivo alternativo, no dimensionar para simultaneidad.
- Normal: Basalt activo; Hermes y Chat disponibles; QMD lectura; MinerU espera.
- Ingestión nocturna: bandeja de entrada documental; si no hay pendientes, no interrumpir. Drenar sesiones y bloquear nuevas inferencias externas; liberar GPU; MinerU Advanced fase 1 sin LLM; recuperar Basalt para fase 2 LLM-aided (heading leveling/merge celdas, validaciones y cuarentena); QMD indexación controlada, suspendiendo consultas si necesario. Mantener fuente inmutable, hashes, trazabilidad, progreso reanudable, no repetir documentos ya admitidos. Ventana, política de sesión activa, recuperación ante fallo y reporte pendientes. No confundir cierre de campaña de conversión con aceptación end-to-end del corpus QMD.
- Multimedia futuro: liberar Basalt y ejecutar motor de generación/edición imagen o vídeo; interfaz propia aceptable (ComfyUI candidato, no seleccionado ni instalar ahora); LFM CPU inicialmente. Restaurar modo normal después.
- Control de exclusividad independiente del LLM, comprobar VRAM liberada y estado real; timers/systemd/API Proxmox candidatos, no implementar orquestador propio sin evaluación. Evitar que Hermes sea único responsable de recuperar el motor del que depende. Bloquear admisión externa sin bloquear llamadas internas autorizadas de posprocesado.

## 4. Jarvis (futuro, fuera de alcance inicial)
N100 16GB Oviedo, capacidad/disponibilidad real por verificar. Domótica, voz, automatizaciones, monitorización y coordinación externa de Skynet; Home Assistant candidato. Jarvis delega inteligencia compleja a Skynet y opera sin LLM para acciones deterministas. Ambos deben poder funcionar independientemente; recuperación local si Jarvis cae; permisos mínimos, no root general. Prever interfaces de control y estado autenticadas. SKY-JARVIS-WEARABLE01 futuro: Nothing Phone (2) Android + Garmin Fenix 8 mediante Assist predeterminado; validar micrófono Bluetooth y autorización; no implementar ahora. No distraer clean install con Jarvis.

## 5. Red (criterio conforme provisional)
Reutilizar dos sedes Oviedo/Gijón, MikroTik, IP públicas dinámicas sin CGNAT, actualización por scripts y subdominio por sede, NAT 80/443 existente a NPM, phpIPAM, DNS dividido y wildcard Let's Encrypt con ACME-DNS propio y renovación automática. Datos aportados por operador; contrastar inventario/configuración real, incluyendo delegación y renovación, antes de cambios. No tocar firewall perimetral ni NAT salvo necesidad demostrada. Separar nombres de servicio de hostname LXC (hermes/search pueden compartir IP); DNS interno para todos, público solo servicios aprobados, destino por sede. HTTPS mediante NPM; no publicar inferencia, QMD, MinerU, MCP, CDP ni terminal directamente. Restringir también tráfico lateral por firewall Proxmox/servicio; tokens individuales por consumidor, autenticación nativa preferida; si no soportada, evaluar proxy/TLS/ACL; secretos fuera de Git. Inventariar y automatizar altas DNS/phpIPAM/NPM cuando sea viable. DonDominio altas manuales por ahora; API comercial no necesaria. Navegador Hermes como candidato futuro, no asumir que DonSeTch sirve para operar formularios. DNS público propio (PowerDNS candidato) diferido; wildcard DNS general descartado por dos sedes; distinguir del certificado wildcard existente. No crear nueva infraestructura DNS ahora.

## 6. Estrategia preferente: construcción paralela (blue-green adaptado)
Conforme provisional por operador. Mantener Skynet actual operativo y construir seis LXC nuevos con IDs, IP, nombres temporales, datos y credenciales separados. No reinstalar sobre CT actuales ni destruirlos.
- Hardware referencia Ryzen 9 7900 12c/24t, 192GB RAM, RTX4060Ti 16GB, ZFS 2x2TB NVMe. Capacidad simultánea NO demostrada; inventario real de CPU, RAM/ARC, discos/pool y otras VM/CT previo. No asumir 4TB útiles. Limitar recursos y cargas nuevas si necesario.
- Instalar ambos Basalt, mantener nuevo motor GPU detenido. Nuevo Hermes/Chat pueden usar temporalmente Basalt actual mediante endpoint autorizado y límites; no cargar dos motores intensivos. Prueba nueva inferencia en ventana autorizada, drenaje y parada antigua, verificación VRAM, arranque nuevo y rollback al antiguo si falla.
- Compartir únicamente artefactos inmutables verificados (modelos) en lectura; separar índices, cachés, bases de datos, perfiles y documentos en proceso. No duplicar grandes pesos innecesariamente ni permitir escritores simultáneos sobre los mismos datos.
- Construir automatizadamente, probar servicios aislados y dependencias, verificar reconstrucción de un LXC nuevo desechable si se autoriza; no destruir producción. Ansible + API Proxmox candidatos, sin selección todavía. Recetas exactas con versiones/pins/checksums, configuración saneada, pruebas, logs, rollback.
- Promoción tras aceptación y backup/restauración verificados: sincronizar datos modificables con ventana de escritura controlada, cambiar endpoints internos/DNS/NPM, comprobar usuarios y dependencias. Rollback explícito de rutas y datos (no perder escrituras posteriores). Mantener entorno antiguo recuperable hasta autorización de retirada.

## 7. Próxima sesión: completar antes de ejecución
1. Revisar/ratificar borrador y Office vs ejecución Hermes (aislamiento y multiusuario).
2. Inventario solo lectura de capacidad y consumidores; recuperar artefactos faltantes de EFFICIENCY01/MASTER (config real saneada, skills, memorias, pin DonSeTch, hashes, unidades, corpus, modelos). No repetir pruebas cerradas.
3. Dimensionar cada LXC: CPU, RAM, rootfs, datos, GPU y límites; presupuesto convivencia + reserva ZFS/host.
4. Diseñar separación aplicaciones/config/datos/modelos/secretos, datasets y propiedad, migración y sincronización.
5. Elegir estrategia de automatización reproducible, layout repo, versiones, plantillas, mantenimiento/actualizaciones, pruebas y rollback.
6. Definir seguridad, DNS y tokens, grafo dependencias, orden de arranque, health checks y gestión modos.
7. Resolver PBS inaccesible/tarea deshabilitada según MASTER; backups consistentes, cobertura de mount points, restauración probada y eventual copia entre sedes. Bloqueante para retirada; no declarar backup disponible sin evidencia.
8. Consolidar decisiones en GitHub y solicitar autorización explícita de despliegue. Ninguna operación de infraestructura autorizada por este borrador.

Checkpoint: debate de mañana completado hasta estrategia paralela; no se ha ejecutado clean install. Reanudar desde este documento, no desde memoria de chats.
