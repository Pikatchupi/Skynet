# Consolidacion post CLEAN INSTALL - 2026-12-22

## Knowledge

GPU batch actualizado al CT272 de produccion.
Servicio: skynet-inference.service.
Conversion: CT270.

Script original instalado en:
  /root/skynet-knowledge-batch-prod.sh

Ventanas GPU exclusivamente bajo autorizacion.

Noche 21 diciembre:
- 6 documentos, 11537 paginas.

Noche 22 diciembre:
- MariaDB, 4292 paginas: error de recursion MinerU.
- Segunda ejecucion sin MariaDB: 8 documentos, 9304 paginas.
- Conversion RC=0 y Basalt restaurado.
- Health loaded=true.
- No se ha establecido una exclusion permanente de MariaDB.

Balance:
- Inicial: 42 documentos, 46643 paginas.
- Convertidos: 14 documentos, 20841 paginas.
- Pendientes: 27 documentos, 21510 paginas.
- MariaDB pendiente de diagnostico: 1 documento, 4292 paginas.

Pendiente: postprocesado, indexacion QMD y aceptacion
de recuperacion documental.

## Branding

restore-branding.sh es el envoltorio de seguridad.
restore-branding-original.sh conserva el script real.

El original debe recuperarse junto a sus activos en:
  /root/skynet-deployment/branding/restore-branding.sh

Usar explicitamente CT276 para SKYNET.
El valor predeterminado historico CT257 corresponde a SKYDEV.
No ejecutar el original sin indicar el destino.

## Infraestructura

Vease clean-install/infrastructure/README.md.

## Cierre pendiente

- Manifiestos completos de reconstruccion.
- Artefactos privados y dependencias offline.
- Primera ejecucion nocturna del nuevo coordinador.
- Restauracion PBS aislada.
- Arranque integral y recuperacion de servicios.
- Analisis de calidad del benchmark Herminio.
- Aceptacion Knowledge/QMD.
- Promocion formal autorizada por el usuario.
