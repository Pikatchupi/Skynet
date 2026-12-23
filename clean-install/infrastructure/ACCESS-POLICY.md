# SKYNET - Infrastructure access and provisioning policy

Approved baseline: 2026-12-23.

## Principles

- Reliability first. Autonomy second. Human judgment always.
- Infrastructure identities are independent of replaceable agents.
- Use native tools and persistent service identities.
- Apply least privilege according to environment and service.
- Technical permissions do not imply operational authorization.
- Never store credentials or private keys in Git.
- Agents must not grant themselves additional privileges.

## Environment authority

| Operation | SKYNET / NAS | SKYDEV | SKYLAB |
|---|---|---|---|
| Read-only inspection | Allowed | Allowed | Allowed |
| Diagnostics | Allowed | Allowed | Allowed |
| Service administration | Explicit approval | Delegated within scope | Delegated within scope |
| Software installation | Explicit approval | Delegated within scope | Delegated within scope |
| Machine creation | Explicit approval | Explicit approval | Approved lifecycle policy |
| Destructive operations | Explicit approval | Explicit approval | Explicit approval |
| GPU reassignment | Explicit approval | Explicit approval | Explicit approval |
| Access to secrets | Explicit service scope | Explicit service scope | Explicit service scope |

SKYLAB autonomous provisioning remains disabled until its
lifecycle policy and resource limits have been accepted.

## Standard Linux infrastructure identity

Every newly provisioned Linux infrastructure container must
implement the approved access baseline before delivery.

- Dedicated infrastructure account: henry.
- Dedicated operator group: skynet-operators.
- SSH public-key authentication using the existing identity.
- No unrestricted root SSH or blanket passwordless sudo.
- Verified SSH host keys and strict host-key checking.
- Journal access through systemd-journal where applicable.
- Read-only access to authorized operational data and logs.
- Service-specific permissions according to environment.
- Privileged operations only through approved mechanisms.

Before creating users or groups, check existing UID/GID
assignments and orphaned file ownership.

Do not assume numeric UID/GID consistency between containers.
Shared storage requires explicit identity mapping.

Do not grant recursive access to entire filesystems,
credential directories, private user data or secret stores.

Use group-based permissions and targeted ACLs when required.
Default ACLs must preserve authorized access to new artifacts.
Validate effective permissions as the actual infrastructure user.

## Proxmox access

Use native Proxmox REST with the configured service identity.
Use SSH for operating system inspection and diagnostics.

The approved host diagnostic wrapper is:

    sudo -n /usr/local/sbin/skynet-host-diagnostics

This is not authorization for unrestricted privileged commands.

Pool permissions, Linux permissions and operational approval
are separate controls.

## Mandatory provisioning workflow

For every authorized new container:

1. Determine environment, scope and resource limits.
2. Allocate ID, hostname, storage and network configuration.
3. Create the container using the approved native procedure.
4. Register IPAM and DNS.
5. Apply the standard infrastructure identity and access policy.
6. Apply service-specific permissions.
7. Verify SSH identity and pin the host key from a trusted source.
8. Verify effective read and administrative permissions.
9. Verify prohibited operations remain unavailable.
10. Configure backup, startup and recovery policy.
11. Update the authoritative inventory and operational map.
12. Register service capabilities and relevant skills.
13. Verify actual service functionality.
14. Report results, limitations and recovery procedure.

A container is not delivered until applicable checks pass.

If an approved mechanism cannot apply the required permissions,
stop and report the blocker. Do not invent alternative credentials,
escalate privileges or bypass security controls.

## Persistence and recovery

- Preserve infrastructure identities across agent replacement.
- Keep encrypted credential backups outside the agent container.
- Version access policies, templates and deployment procedures.
- Verify access and policy compliance after upgrades and restores.
- Never replace working credentials without authorization.

## Implementation status

The SSH baseline is validated on prxsky1, prxovi1 and
SKYNET CT270, CT271, CT272, CT275 and CT276.

Host diagnostics are validated on both Proxmox hosts.
Read-only ingestion artifact access is validated on CT270.

The automated provisioning implementation remains pending.
Privileged production modification mechanisms remain pending.
Existing SKYDEV containers are not modified by this policy update.
