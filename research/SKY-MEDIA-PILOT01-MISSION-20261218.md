# SKY-MEDIA-PILOT01 — ComfyUI / autonomous infrastructure pilot

Status: proposed execution contract, operator approval required before infrastructure writes.
Date: 2026-12-18.

## Objective
Evaluate Hermes as an autonomous infrastructure operator and prepare a native ComfyUI installation for later GPU validation. Not a production deployment or clean-install cutover.

## Scope and limits
- Host prxsky1, pool SKYNET-LAB, new disposable unprivileged Debian 13 LXC, native installation (no Docker).
- Candidate ceilings: 8 vCPU, 48 GiB RAM, 40 GiB rootfs on tank-sata01 or tank-sata02 subject to actual free capacity. Separate model storage preferred; no host bind mount or changes to shared model store without separate approval. Total additional disk budget 80 GiB including models and dependencies. Check actual disk headroom and report if constraints cannot be met.
- Select free CTID and IP autonomously. Oviedo IA administrative group subnetId 28; real LAN /24 gateway 192.168.0.254. Follow phpipam-management skill and cross-check availability including stopped guests. If inventory visibility is incomplete state the uncertainty and seek operator approval.
- Do not stop or change Basalt CT250, GPU configuration, production guests, VM103 or CT900. No GPU assignment, CUDA runtime execution on host GPU, firewall/NAT changes, NPM publication or public DNS. No privileged container or broad host SSH credentials.
- No changes to Hermes configuration, skills, credentials or permissions as workaround. No automatic upgrades of existing infrastructure.
- Respect all existing skills and exact-payload approval gates for infrastructure mutations. First return a consolidated plan with exact proposed IP reservation, CT creation, DNS record if needed, guest access mechanism, dependencies/model download sources, disk budgets and rollback. Wait for explicit approval; do not infer it from this document. For later mutations not covered by approval, ask separately.
- If guest bootstrap cannot be achieved using existing approved tools, report the exact blocker and minimal operator action; do not bypass restrictions.

## Work after approval
1. Inspect available tools, official ComfyUI installation documentation and supported PyTorch/model compatibility. Choose stable revisions; prefer official repositories, official model sources, safetensors where applicable, no arbitrary custom nodes or remote code. Record licenses, versions and hashes where available. Select one image model appropriate for RTX4060Ti 16GB (Z-Image Turbo candidate; verify compatibility and size, do not download multiple models).
2. Reserve approved IP in phpIPAM and verify returned ID. Create approved LXC, verify its config, network and guest access. Update registration with observed MAC when separately approved if required. DNS only if explicitly approved; no proxy publication.
3. Install native ComfyUI in isolated Python environment using documented supported dependency versions. Prepare systemd service with restricted service identity, local-only binding for initial CPU smoke check; no network exposure outside approved scope. No GPU use during this phase. Download only chosen model within budget. Check paths, integrity and dependencies.
4. Verify CPU-only application startup/API health and workflow/model availability without requiring full CPU inference. Do not claim GPU generation or performance validated. Stop test service if unnecessary after verification.
5. Produce reproducible installation recipe, inventory, precise commands and outcomes, failure evidence, rollback procedure, remaining GPU handoff test and acceptance checklist. Record secrets by path only. Persist report under research/SKY-MEDIA-PILOT01-RESULTS-20261218.md and recipes under a dedicated pilot directory in repository. Use GitHub skill, sync with remote before committing, avoid overwriting unrelated work, no force push. First real push verifies GitHub write.
6. If blocked, document partial results and stop at safe boundary, rather than inventing workaround or running indefinitely.

## Acceptance
- Basalt and existing infrastructure unchanged.
- Approved LXC and IPAM record consistent, model and native ComfyUI prepared within limits.
- CPU startup/health evidence or explicit blocker; GPU and HTTPS deferred.
- Reproducible recipe and evidence committed to GitHub or exact push failure reported.
- Rollback targets only resources created in this pilot and requires approval before deletion.
