# Artefactos operativos de Basalt (CT250) —INSTALL01-D

Origen: /root/skynet-install01-basalt-evidence.tar.gz (operador), CT250. Scan de secretos ejecutado sobre todos los ficheros de texto (regex estricta) y sobre el binario .prof vía strings: sin coincidencias.

| Fichero | Contenido |
|---|---|
| skynet-inference.service | Unidad systemd original (ExecStart --max-running 1, --health-loading 503) |
| 90-lab-concurrency.conf | Drop-in operativo: ExecStart= vacío + --max-running 8 |
| b15d-operational.json | Config operativa 729 B (idéntica al tamaño evidenceado): modelo DFlash2 basalt-final-20261212T104324Z, alias qwen4-base, ctx 131072, kv int8, drafter dflash2, perfil qwen4exp-40x256.prof, server 0.0.0.0:8134 |
| build-basalt.sh | Receta de build: clone https://github.com/KurrynDev13/Basalt-Ada.git --depth 1, CUDA 13.5, arch 89, BASALT_MODELS=qwen4exp, cmake Release + ninja basalt |
| qwen4exp-40x256.prof | Perfil de expertos binario (81940 B) referenciado por la config |
| basalt-build-20261211.log | Log build incremental (23 pasos) |
| basalt-multi-build.log | Log build multi-modelo completo (455 objetivos, 579 líneas) |
| CMakeCache-build.txt / CMakeCache-build-multi.txt | Configuración CMake de build/ (qwen4exp) y build-multi/ (qwen4exp;qwen35): Release, CUDA_ARCHITECTURES=89, nvcc /usr/local/cuda-13.5 |

Pendiente (no capturado en el tar): SHA256 del artefacto modelo .basalt; árbol de procesos en vivo (modelo de procesos corregido por el operador: servidor HTTP Python + motor de inferencia ELF nativo como proceso hijo — ver research/HERMES-INSTALL01D-TARGET-ARCH-20261217.md §3).
