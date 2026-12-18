---
name: phpipam-management
description: Use for phpIPAM (Skynet) tasks; writes require approval.
---

# phpIPAM management (Skynet)

phpIPAM REST API for the Skynet estate. App id `herminio`.

## Versions (do not conflate)

- Installed phpIPAM: **1.8.1** (stated by operator, dic-2026).
- API documentation consulted during SKY-IPAM01: **1.9.1** (phpipam.net/api).
- Endpoint availability/behavior may differ between versions. Verify per call; never assume the 1.9.1 documentation matches the installed instance.

## Connection

- Base URL: `https://ipadm.pika.com.es/api/herminio/`
- Auth: header file, never inline, never logged, never read into context: `curl -s -H @/root/.hermes/secrets/phpipam.header <URL>`
- DNS normally resolves (to 192.168.0.198, the NPM). If resolution fails, add `--resolve ipadm.pika.com.es:443:192.168.0.198`.
- Every call: check HTTP code AND JSON body (`code`, `success`, `data` or `message` as appropriate), not only curl's exit status. Always set a max wait, e.g. `--max-time 30`; handle unexpected status, empty or malformed JSON explicitly. GET/DELETE tested 200; POST tested 201.
- Dynamic tokens (if ever used) expire after 6 h and require `url_rewrite` on the server. Prefer the static header file.

## Endpoints

- **Verified** (GET 200 during SKY-IPAM01, dic-2026): `sections/`, `subnets/`, `devices/`, `addresses/all/`.
- **Verified (INFRA01-I, installed 1.8.1)**: GET `subnets/28/`, `subnets/28/addresses/`, `subnets/28/first_free/`, `addresses/192.168.0.163/28/` (200); POST `addresses/` with JSON `subnetId`, `ip`, `hostname`, `description` (201, returned `id`); DELETE `addresses/{id}/` (200). Temporary record 66 created, read and deleted; original five records unchanged. PATCH remains untested.
- **Documentation-only** (1.9.1 docs, never executed against the installed 1.8.1): `addresses/search_hostname/`, `addresses/search_mac/`, `addresses/first_free/`, `subnets/{id}/usage/`, `subnets/overlapping/`, `subnets/cidr/`, `devices/{id}/subnets/`, `devices/search/`. Treat as unverified until a real call proves them.

## Approval rule (mandatory)

- Read-only GETs: proceed freely as part of audits.
- ANY write (POST/PATCH/DELETE) or discovery/scan endpoint: STOP, present the exact payload to the human, and require explicit approval first. Creation and deletion are verified; this does not authorize future writes. Never delete or overwrite an existing assignment merely because it does not respond. Before DELETE verify exact ID, IP, subnet and identity/ownership.
- Never print, log, or echo the credential file content.

## Audit workflow (proven, SKY-IPAM01)

1. Dump the verified collections into working-dir JSON; persist after each milestone.
2. Check discovery evidence: if `lastSeen` is epoch 1 everywhere / scanAgent off, phpIPAM holds NO activity data and is not an infallible source (master guide §5 warning).
3. Cross-check against Proxmox via MCP `mcp__proxmox_skynet__proxmox_get_container` / `_get_vm` (ip_addresses + hwaddr) and against GitHub docs (`/opt/skynet-repo`).
4. Confirm device identity only with converging evidence — IP, MAC, hostname AND evidence origin. Container name ≠ guest hostname ≠ hosted service; they need not match (e.g. CT `openwebui-clean` hosts the Open WebUI service).
5. No ICMP reply ≠ obsolete. A duplicate hostname may be different interfaces (LAN/WLAN) of the same device. A stopped guest is not obsolete — classify separately.
6. Audit findings are provisional: persist them in a dated report (SKY-IPAM01 → `research/SKY-IPAM01-CONCILIATION-20261217.md`); never promote them to permanent estate facts without later verification.

## Selecting and reserving addresses

1. Identify the correct site and administrative address group in IPAM, not an arbitrary free IP. IA Oviedo is subnetId 28, 192.168.0.160/27; the actual LAN interface mask is /24, gateway 192.168.0.254. Group masks are administrative, not VLANs or routed subnets.
2. Use first_free and registered addresses as candidate sources only. IPAM is currently incomplete. Cross-check Proxmox inventory and guest configurations including stopped machines, both hypervisors where accessible, MikroTik DHCP leases/reservations, ARP and static DNS, and ping/neighbor checks. ARP/ping absence is not proof of freedom. If visibility is incomplete report the gap; do not silently claim certainty.
3. Present exact proposed reservation and scope to operator for approval. Recheck availability immediately before POST; if conflict or ambiguous response stop and reconcile, do not overwrite. Verify created ID and attributes. Record provenance and retain reservation during provisioning. Roll back only the exact newly created record after confirming no live device depends on it and obtaining approval.
4. SKY-IPAM02 backlog: reconcile inventory and evaluate native discovery/availability cron. Until then keep cross-checks mandatory. Never automatically release an address on failed ping.

## Estate structure (stable reference)

- Sections: 1 Skynet (Oviedo, 192.168.0.0/24), 3 Trilinet (Gijon, 192.168.1.0/24). Gateways: MikrotikOvi (0.254), MikrotikJg (1.254).
- Cluster visible to the current MCP: single node `prxsky1`. The 0.192/27 services block belongs to a host outside the inventoriable scope (master guide attributes it to `prxovi1` — verify before relying on that name).

## Versionado

Repo copy: `skills/phpipam-management/SKILL.md`. Keep both copies in sync; mention the sync in the commit message.
