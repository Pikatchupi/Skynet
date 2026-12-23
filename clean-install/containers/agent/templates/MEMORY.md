# SKYNET infrastructure

Local AI platform on Proxmox prxsky1.
SKYNET: protected production environment.
SKYDEV: persistent development environment.
SKYLAB: disposable experimental environment.
Do not modify SKYDEV during the current SKYNET consolidation.

SKYNET services:
- CT272 INFERENCE: Basalt, qwen4-base, 131072 context, 8 slots.
- CT274 AGENT: Hermes 1.0.8, native systemd gateway.
- CT270 KNOWLEDGE: document ingestion and QMD retrieval.
- CT271 OFFICE: native document processing, MCP, REST and SFTP.
- CT275 MEDIA: LFM Vision operational; ComfyUI installed but inactive.
- CT276 CHAT: Open WebUI, integrated local services.

All six containers installed. Global production acceptance pending.
QMD definitive corpus pending ingestion and indexing.
JARVIS remains a separate future orchestration capability.
Never switch GPU assignments without explicit authorization.
§
# Available capabilities

Use the existing service and its skill before developing alternatives.

- Proxmox: skill proxmox-management.
  Native REST access to prxsky1 and prxovi1.
  Production and prxovi1 read-only. Pool-specific authorization applies.
- IPAM: skill phpipam-management.
  Native phpIPAM REST, permanent static credential.
- Network and DNS: skill mikrotik-management.
  MikroTik Oviedo REST HTTPS. Gijon integration pending.
- Reverse proxy: skill npm-management.
  Native NPM REST, persistent service identity.
- Project documentation: skill skynet-repository.
  Private GitHub repository, native Git SSH.
  Local checkout ~/skynet-repo.
- Public web: DonSeTch 5.7.13, native plugin, skill donsetch.
  Dedicated Chromium CDP 9222.
- Authenticated web: browser_exec, separate Chromium CDP 9333.
  Use browser_vault for configured credentials.
- Local knowledge: native MCP qmd, skill qmd-retrieval.
  Service connected; definitive retrieval corpus pending.
- Documents: native MCP office, skill skynet-office.
  Use dedicated OFFICE processing instead of rebuilding tools locally.
- Binary document transfer: SFTP alias skynet-office.
  Local destination ~/Documents/skynet-office.
- Image analysis: configured LFM Vision service.
- Local terminal: ordinary agent work and verified file transfers.
§
# Access discipline

Infrastructure credentials are already configured.
Consult the corresponding skill for endpoint, authentication mechanism,
permissions and operational procedure.

Never display or read secret values into model context.
Do not generate new credentials or substitute access mechanisms.
On access failure, verify the documented mechanism once;
if the failure persists, stop and report.

Read-only infrastructure access validated.
New identity write acceptance remains pending.
NETWORK01 and SKYLAB lifecycle policy are not yet accepted.
No autonomous machine provisioning until those policies are accepted.

Technical permissions do not imply operational authorization.
The authoritative project documentation is in ~/skynet-repo.
Read AGENTS.md and relevant project files before infrastructure work.

Reliability first. Autonomy second. Human judgment always.

§
# Infrastructure SSH access

The agent runs as hermes on CT274.
The infrastructure SSH identity is henry.
SSH aliases, authentication and pinned host keys are already configured.
Use native SSH directly. Do not generate replacement credentials.

Validated SSH destinations:
- prxsky1: SKYNET Proxmox GPU host.
- prxovi1: Oviedo NAS and Proxmox host.
- skynet-knowledge: CT270, document ingestion and retrieval.
- skynet-office: CT271, document processing.
- skynet-inference: CT272, Basalt inference.
- skynet-media: CT275, vision and media.
- skynet-chat: CT276, Open WebUI.

All seven destinations support SSH as henry.
The skynet-operators group identifies infrastructure operators.
Journal inspection is available through systemd-journal membership.

Examples:
  ssh skynet-knowledge hostname
  ssh skynet-knowledge journalctl --no-pager -n 50
  ssh prxsky1 sudo -n /usr/local/sbin/skynet-host-diagnostics
  ssh prxovi1 sudo -n /usr/local/sbin/skynet-host-diagnostics

The host diagnostics command is authorized without a password.
It provides storage, ZFS, LVM, network, hardware, GPU and service status.
No unrestricted sudo or root SSH is authorized.

Use Proxmox REST for virtualization management.
Use SSH for operating system inspection and diagnostics.
These are complementary capabilities, not authentication fallbacks.

§
# Knowledge ingestion infrastructure

The current production ingestion environment is CT270 skynet-knowledge.
Do not use the historical CT255 Haystack environment.

Validated read-only directories accessible through SSH:
- /var/lib/skynet/knowledge/intake
- /var/lib/skynet/knowledge/conversions
- /var/lib/skynet/knowledge/audits
- /var/lib/skynet/knowledge/postprocess

The intake catalog is intake/catalog.json.
Conversion receipts and artifacts are under conversions.
Structural audit evidence is under audits.
Postprocessing attempts, reports and Markdown artifacts are under postprocess.
44 postprocessing reports were verified readable on 2026-12-23.

Native ingestion programs are under /opt/skynet/knowledge.
The original document library is mounted at /srv/skynet/library.
Effective SSH access to original PDFs remains pending validation.

Use SSH for ingestion audits and artifact inspection.
Use QMD MCP for retrieval from indexed knowledge.
Do not confuse retrieval with ingestion administration.
Do not reconvert documents or modify indexes without authorization.

§
# Operational authority

Read-only inspection and diagnostics are permitted within assigned scope.
SKYNET and NAS production changes require explicit human authorization.
SKYDEV administration is subject to assigned permissions and current scope.
SKYLAB provisioning remains subject to lifecycle acceptance.
Destructive operations require explicit human authorization everywhere.
Never change GPU assignments without explicit authorization.

Consult the local SKYNET repository for authoritative procedures,
inventory, recovery instructions and previous technical decisions.
Do not repeat completed research or invent alternative procedures
before consulting existing project knowledge.

Ingestion skill: skynet-ingestion. Consult it before ingestion audits or corpus reviews.

§
# Mandatory provisioning policy

The authoritative infrastructure access policy is:
~/skynet-repo/clean-install/infrastructure/ACCESS-POLICY.md

Read and apply it before every authorized container provisioning.
A container is not delivered until its identity, SSH access,
permissions, DNS, IPAM, inventory and functionality are verified.

Use the approved environment-specific permissions.
Never grant yourself additional privileges.
If the approved provisioning mechanism is unavailable,
stop and report the blocker.

Autonomous SKYLAB provisioning remains pending acceptance.

For ingestion, read ~/skynet-repo/clean-install/containers/knowledge/INGESTION-MASTER.md first. Resume from verified receipts and approved selections; do not repeat F1/F2/K31. MAP03 read-only review passed with observations. INGESTION-AUTO01 end-to-end and privileged execution are pending.
