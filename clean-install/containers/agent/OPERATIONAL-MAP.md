# SKYNET agent operational map

Checkpoint: 2026-12-23.

## Persistent configuration

Agent container: CT274.
Runtime user: hermes.

- SOUL: ~/.hermes/SOUL.md
- Memory: ~/.hermes/memories/MEMORY.md
- Memory limit: memory.memory_char_limit = 16384
- CLI wrapper: /home/hermes/.local/bin/hermes
- System CLI symlink:
  /usr/local/bin/hermes -> /home/hermes/.local/bin/hermes

The CLI symlink is installed by root.
Run Hermes as its service user, not as root.

Templates are stored in templates/.
Restore or merge them during clean installation.
Do not overwrite subsequently accumulated memories blindly.

Install the repository skynet-ingestion skill under:
~/.hermes/skills/research/skynet-ingestion/

## Infrastructure identity

The infrastructure SSH identity is henry.
Seven SSH destinations have been validated.
Use existing configured aliases and pinned host keys.
Credentials and private keys must remain outside Git.

The operational map is independent of Basalt and Qwen.
The agent must load the map into its session context.

## Acceptance and pending items

- New-session memory injection and compression behavior.
- Original PDF read access: four hashes validated in MAP03; wider access as needed.
- Encrypted backup of the new SSH identity.
- Authorized privileged production modification mechanism.
- Autonomous read-only ingestion review: MAP03 PASS with observations.
- Final corpus acceptance and promotion: PASS (KNOWLEDGE09; see ../knowledge/ACCEPTANCE-20261223.md). Agent efficiency REVIEW.

## Post-update checks

Verify CLI version, symlink, memory limit, active skills,
SSH access and effective memory availability.

## Mandatory provisioning policy

See ../../infrastructure/ACCESS-POLICY.md.

Apply the approved infrastructure access baseline to every
new container before delivery.

The policy is mandatory; automated implementation and
delegated provisioning acceptance remain pending.

## Document ingestion entry point

Read [INGESTION-MASTER](../knowledge/INGESTION-MASTER.md) and its mandatory
[execution annex](../knowledge/INGESTION-EXECUTION.md) in full before any
Knowledge ingestion or QMD indexing. Consult the current checkpoint, not
historical lab paths. Skill skynet-ingestion points to this document.
INGESTION-AUTO01 is pending implementation and end-to-end acceptance after the agent discipline/efficiency review.
