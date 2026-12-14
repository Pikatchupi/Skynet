# Agent execution isolation — decision 2026-12-15

## Current LAB
- Continue functional evaluation in CT251 with native Hermes Computer Use / Agent Screen. A01 graphical desktop installation/start has been proposed; completion not yet confirmed.
- Existing Qwen4/Basalt inference CT250 and LFM CPU vision CT253 remain unchanged. Hermes auxiliary vision tested through vision_analyze; desktop screenshot/control path still pending validation.
- Open WebUI integrated auxiliary vision deferred by user decision; no Vision Bridge installation required now.
- Prioritize useful functional tests, not production hardening or custom agent development. Use only authorized lab targets; do not treat LAB as authorization for uncontrolled production actions.

## Clean Skynet 3.0 installation
User explicitly agreed to revisit security and isolation during the clean installation. Design goal: separate Hermes orchestration from the environment executing shell commands, browser activity and graphical actions. Prefer a dedicated execution VM over an LXC for stronger isolation, subject to verifying native Hermes remote execution and Computer Use support before choosing the implementation.

- Dedicated execution identity and least privilege; no direct agent access to the Proxmox management plane.
- Restricted network paths and scoped credentials for authorized targets; avoid exposing unrelated secrets and services.
- Human approval for critical or destructive operations; auditable actions.
- Disposable or restorable execution environment, snapshots and controlled workspace/file exchange.
- Separate normal chatbot accounts from agent execution and administrative privileges.
- Review prompt injection risks from external documents/web pages and tool outputs.

This is a design decision, not an implemented security architecture. Do not start a redesign or create a new VM during current LAB testing merely to satisfy this future requirement. Verify upstream supported isolation mechanisms before the clean install; avoid custom orchestration where possible.
