# MEDIA CT275 — 2026-12-21

[Checkpoint y evidencia MEDIA01](MEDIA01-CLOSURE-20261221.md). Instalación nativa LFM CPU y ComfyUI CPU en reserva. Reconstrucciones de los bloques que pasaron, sintaxis revisada, aún no reejecutadas:
1. `./provision-base.sh --apply` (IP/DNS/CT libre).
2. `./install-vision.sh --apply` (fuente modelos CT253 solo lectura; hashes fijados; si no está disponible restaurar archivos desde backup privado con hashes exactos).
3. `python3 smoke-vision.py` (imagen sintética en memoria, resultado semántico humano).
4. `./install-comfyui-reserve.sh --apply` (CPU, smoke API, termina inactivo y disabled; no modelos generativos ni GPU).
5. `../agent/configure-vision.sh --apply` cuando CT274 está preparado (FQDN, backup, gateway reinicia; evita aplicarlo en servicio activo sin ventana).

No modificar GPU, no activar generación, no optimizar LFM en esta fase. Backup de pesos y pins fuera de Git; conservar CT253. Verificar modelos, recursos, API y respuesta semántica, no solo health.
