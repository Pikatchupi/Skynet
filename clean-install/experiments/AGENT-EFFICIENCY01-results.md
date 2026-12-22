# AGENT-EFFICIENCY01 — resultados completos de latencia

Continuación de [protocolo y recuperación](AGENT-EFFICIENCY01.md). 15/15 RC0. Calidad y tokens pendientes de inspección de JSONL. No cambios permanentes.

```csv
mode,run,seconds,rc
default,1,69.94,0
low,1,36.95,0
none,1,26.62,0
default,2,39.32,0
low,2,83.39,0
none,2,18.73,0
default,3,29.02,0
low,3,44.58,0
none,3,20.85,0
default,4,32.63,0
low,4,110.79,0
none,4,22.51,0
default,5,67.25,0
low,5,133.34,0
none,5,14.46,0
```

| Mode | Mean | Median | Min | Max |
|---|---:|---:|---:|---:|
| default |47.63|39.32|29.02|69.94|
| low |81.81|83.39|36.95|133.34|
| none |20.63|20.85|14.46|26.62|

NONE 2.31x faster than default, 3.97x faster than explicit LOW by mean. All NONE runs faster than all other runs. LOW explicit slower than default despite YAML low; verify effective gateway/provider request and sampling variability, do not assume cause. RC0 does not prove semantic correctness. Fixed order per round is a potential confound.

Raw evidence remains in CT274 /home/hermes/benchmarks/efficiency-20261221-235242. Preserve exact script, prompt, results and JSONL; inspect/redact before Git publication. Tomorrow read both experiment documents, extract final result events, token counts, session IDs, tool calls, time to first tool, and assess all 15 responses. Then real read-only Proxmox task comparison. No promotion of NONE yet.
