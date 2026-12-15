# Vision improvement — Skynet Research backlog — 2026-12-15

Status: PENDING / deferred, not authorized for immediate execution. User prioritizes OW05 documents/ofimática, OW06 acceptance, then Hermes Personal OPO. OW04 remains closed at LAB functional scope (dea090e). Keep existing LFM2.5-VL-3B Q4_K_M, CT253, Vision Bridge and Qwen/Basalt unchanged.

## Candidates
- VIS-R02: LiquidAI/LFM3-VL-2B-GGUF, candidate Q8_0 and matching projector. https://huggingface.co/LiquidAI/LFM3-VL-2B-GGUF
- VIS-R03: qvac/VisionPsy2-850M-GGUF, candidate Q8_0 and matching projector. https://huggingface.co/qvac/VisionPsy2-850M-GGUF

Candidate shortlist from discussion, not verified locally or selected as winners. Recheck availability, official model cards, CPU compatibility, licensing, exact artifacts and required llama.cpp revision when research resumes. Prefer CPU-only, isolated research ports/services, no GPU use or production service changes. Account for shared physical CPU/RAM. Compare against current LFM on a small matched set: illustration/spatial details, SAP screenshot, Oracle console, chart, document table. Measure fidelity, OCR, spatial relations, latency, resources; verify winner in both Hermes and Open WebUI before any promotion. No downloads, installs, updates or benchmarks now. Reassess newer alternatives at resumption.
