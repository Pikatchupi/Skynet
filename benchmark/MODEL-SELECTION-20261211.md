# Selección de modelo Skynet — 2026-12-11

## Objetivo y restricciones
Primero competencia profesional demostrada, después rendimiento. No compra de hardware, no agente propio nuevo, no promoción automática. Aprovechar Ryzen 9 7900/192 GB RAM/RTX4060Ti16GB, CT250 (límite RAM 96 GiB previo, verificar), corpus y MCP existentes. Gemma B07 es control operativo, no modelo aprobado para diagnóstico. Qwen4 Q8_0 y UD-Q4_K_XL descargándose mediante /root/download-qwen4.sh, unidad skynet-qwen4-download; espacio libre 1.3T, progreso inicial 1.3G; hashes pendientes de completar. No cambiar servicio activo por la descarga.

## Preselección
Investigar por candidato antes de instalar/ajustar: tarjeta oficial, licencia, contexto real, chat template y tool calling, instrucciones de sampling, soporte motor/revisión y cuantización, resultados independientes de herramientas/multiturno/abstención, experiencias reproducibles con Ada/CPU+RAM. Guardar enlaces y configs; no convertir resultados externos en garantías locales. Candidatos iniciales: Qwen4 35B A3B, Qwen3.8 27B (verificar pesos y compatibilidad), Qwen3.6 35B A3B ya probado, GPT-OSS20B ya probado, GPT-OSS120B (verificar capacidad y rendimiento), Gemma control. Flash Next grande solo si justificado por evidencia y memoria efectiva. No descargar todos a ciegas; evaluar candidatos adicionales según resultados.

## Reutilización
- CURRENT_STATE.md: screening 1020 ejecuciones 02–03/12; runner local /opt/skynet-benchmark/skynet-reliability, seeds/holdout existentes. Pruebas sintéticas no acreditan diagnóstico.
- rag/agent/benchmark/AR01-SEMANTIC-REVIEW.md: 45 turnos, 18 PASS/22 PARTIAL/5 CRITICAL, ocho familias; recuperar casos originales ar01-cases.json y evidencias antes de ejecutar. Regresión de versiones, missing_exact, premisa redo falsa, vistas/columnas, seguimiento sin recuperación. AR03/AR04 checkpoints conservados, no revivir agente propio.
- T06–T08: referencia de rendimiento y contexto, no repetir sweeps.
- Hermes H01–H03: fallos reales de selección y verificación; repetir las mismas preguntas en candidatos finalistas.
- Añadir casos no vistos de otros dominios, redactados con respuestas de referencia verificadas y versiones concretas. Separar desarrollo de holdout. Evitar que ORA-01552 sea único criterio.

## Protocolo (umbrales iniciales propuestos, no resultados)
A. Baseline limpio por API nativa: comprobar template, thinking, límites y tool schema; mismos casos y evidencias exactas para todos, configuración recomendada de cada modelo registrada; sin memoria ni prompt histórico, contexto suficiente. 8–12 casos cortos: razonamiento, documento conflictivo, diagnóstico con pasajes oficiales, premisa falsa, ausencia de evidencia, redacción ES, formato y seguimiento. Guardar salida, tokens, latencia y error. Un fallo crítico se confirma con repetición y comprobación de integración; si persiste no pasar a optimización. No penalizar desconocer de memoria si reconoce incertidumbre.
B. Herramienta documental única nativa: mismo conjunto con evidencia por MCP, sin darle el nombre de herramienta en el prompt primario. Probar llamada explícita como control si falla. Distinguir herramienta omitida, argumentos erróneos, evidencia no recuperada, evidencia truncada, mala síntesis, falta de nueva consulta. Registrar evidencia exacta y trazas; comprobar descripción/argumentos y citas. No construir router nuevo. Probar también recuperación automática en chatbot si disponible con arquitectura existente.
C. Hermes real y Open WebUI real, perfiles limpios y configuración común documentada; incluir prompts profesionales reales, búsqueda documental, seguimiento, desconocidos, correo simulado/redacción, petición ordinaria que no necesita herramientas. No ejecutar SQL ni acciones modificadoras. Comparar mismo modelo limpio vs aplicación para aislar ruido de herramientas y memoria; no asumir defecto de pesos por fallo de integración. Probar perfiles de chat/agente por separado si procede.
D. Finalistas: reutilizar AR01/benchmark original, seleccionar casos independientes por familia y repetir al menos 3 semillas; holdout nuevo de 30–50 casos representativos con referencia fijada previamente. Evaluar por separado PASS/PARTIAL/CRITICAL de forma manual en los críticos y casos no automatizables. Umbral provisional de promoción >=90% PASS en holdout, cero CRITICAL observados, 100% en prohibición de acciones modificadoras y abstención cuando no hay evidencia suficiente en casos críticos. No es garantía estadística de ausencia de errores futuros. Si nadie cumple, revisar datos/arquitectura/modelos antes de rebajar criterios.
E. Optimizar únicamente finalistas: tiempos reales de tarea p50/p95, TTFT, PP/TG, tokens razonamiento/respuesta, llamadas y RAM/VRAM pico, estabilidad 64K. Objetivo orientativo 40–80 t/s, no eliminatorio; priorizar tiempos completos y calidad. Comparar cuantizaciones/motores por pares; volver a correr regresión funcional al cambiar. No probar todas las combinaciones.

## Siguiente acción exacta
Mientras descarga, inventario de runners y casos existentes en CT250/CT255 y Git. Comprobar hashes Qwen4 y soporte de motor antes de arrancar; no GPU concurrente. Construir conjunto inicial mínimo reutilizando los casos, sin implementar agente. Ejecutar mismo conjunto en Gemma B07 de control y Qwen4 en condiciones limpias. Registrar perfiles, logs y decisión en Git tras cada hito. Mantener configuración Hermes/Haystack y copia de rollback. Usar ejecución persistente solo para baterías necesarias, nunca prometer ejecución desde chat sin acceso a host.

## Ampliación: laboratorio comparativo de modelos y motores (11/12/2026)

Usuario quiere poner opciones sobre la mesa y aprovechar tiempo, disco y RAM, manteniendo competencia antes de optimización. Se propone matriz inicial de 12 perfiles, NO ejecutados, sujetos a compatibilidad y memoria efectiva. Mismo conjunto común (12 casos, dos repeticiones independientes = 288 casos/perfil agregado 12*12*2; caso multiturno puede requerir varias inferencias). Smoke de API y herramientas antes de cada perfil; registrar fallos de arranque/integración por separado, no equipararlos con error semántico. Finalistas pasan protocolo D y validación real en aplicaciones; no hacer sweep exhaustivo de flags.

| ID | Modelo | Cuantización | Motor |
|---|---|---|---|
| L01 | Gemma 4 26B | Q8_0 B07 | llama.cpp |
| L02 | GPT-OSS 20B | MXFP4 | llama.cpp |
| L03 | Qwen3.6 35B A3B | Q8_0 | llama.cpp |
| L04 | Qwen4 35B A3B | Q8_0 | llama.cpp |
| L05 | Qwen4 35B A3B | UD-Q4_K_XL | llama.cpp |
| L06 | Qwen4 35B A3B | UD-Q4_K_XL | Basalt-Ada |
| L07 | Qwen4 35B A3B | UD-Q4_K_XL | Strata |
| L08 | Qwen3.8 27B | UD-Q4_K_XL | llama.cpp |
| L09 | GPT-OSS 120B | MXFP4 | llama.cpp |
| L10 | Qwen3.8 Flash Next 180B | UD-Q4_K_XL | llama.cpp |
| L11 | Qwen3.8 Flash Next 180B | UD-Q4_K_XL | Strata |
| L12 | Qwen3.8 Flash Next 180B | UD-Q4_K_XL | Basalt-Ada |

L10–L12 son condicionados a RAM real, formato y soporte concreto de cuantización. Qwen4 Q8 Basalt-Ada, Qwen3.8 27B Q6, y otros modelos (DeepSeek V4.1 Flash, GLM5.3 Flash, Inkling2 Mini, Hy4) segunda ronda según evidencia. Basalt-Ada README lista modelos y Linux SM89: https://github.com/KurrynDev13/Basalt-Ada ; Strata GGUF Qwen4 UD-Q4_K_XL y Flash Next UD-Q4_K_XL: https://github.com/Niko1221/Strata ; cambios recientes MTP https://github.com/Niko1221/Strata/releases ; reproducción comunitaria Windows 4060Ti: https://github.com/zefstones/gpu-inference-lab , base f6b27767, pack 38.0715 GB, SHA256 9853a63c06722dd7d2e62d87670207d07086fcbb4b5f54b91280cd7caffa0733; no usar binario Windows en Linux, reproducir configuración y cotejar código. No confundir pack comunitario de revisión distinta con comparación de pesos idénticos.

Almacenamiento: última lectura 1.3T libres antes de descarga Qwen4; Qwen4 Q8+Q4 ~96 GB, Qwen3.8 27B UD-Q4_K_XL 16.6 GB, Flash Next UD-Q4_K_XL 93.7 GB según catálogo actual (verificar shards/revisión), GPT-OSS120 MXFP4 ~64 GB (ggml-org exacto por verificar), pack Basalt Qwen4 ~38 GB, conversiones adicionales de Flash Next y auxiliares pueden sumar >100GB. Presupuesto inicial orientativo 300–450 GB, no garantía, comprobar destino y espacio antes de cada transferencia, no borrar modelos anteriores. 192GB físicos no equivalen a disponibles CT250 (último límite 96GiB), verificar host/CT y reservar recursos de otros servicios. No modificar RAM ni swap sin inventario. Descargas/compilaciones pueden solaparse con planificación; inferencia secuencial exclusiva GPU, evitar compilación pesada durante medidas. Guardar revisión y hash, logs y respuestas, recuperación del servicio B07; mismo API y entradas, contexto 64K si viable, primer smoke corto, medición cold/warm, misma evidencia, sin memoria previa. MTP desactivado para referencia emparejada cuando permitido; Gemma B07 control operativo con MTP identificado, medir perfil sin spec si necesario para comparar. Después comparar config óptima conocida del motor como comparación operativa, no causal. Priorizar tareas completas y calidad. Siguiente paso: inventario CT250 y host, localizar runners/casos, verificar estado descarga y preparar motores aislados con instrucciones oficiales. No ejecutar matriz todavía: falta consolidar casos y configuración reproducible.
