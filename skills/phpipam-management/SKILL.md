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
- Every call: check HTTP code AND JSON body (`code`/`data` fields), not only curl's exit status. Always set a max wait, e.g. `--max-time 30`; handle non-200 and empty/malformed JSON explicitly.
- Dynamic tokens (if ever used) expire after 6 h and require `url_rewrite` on the server. Prefer the static header file.

## Endpoints

- **Verified** (GET 200 during SKY-IPAM01, dic-2026): `sections/`, `subnets/`, `devices/`, `addresses/all/`.
- **Documentation-only** (1.9.1 docs, never executed against the installed 1.8.1): `addresses/search_hostname/`, `addresses/search_mac/`, `addresses/first_free/`, `subnets/{id}/usage/`, `subnets/overlapping/`, `subnets/cidr/`, `devices/{id}/subnets/`, `devices/search/`. Treat as unverified until a real call proves them.

## Approval rule (mandatory)

- Read-only GETs: proceed freely as part of audits.
- ANY write (POST/PATCH/DELETE) or discovery/scan endpoint: STOP, present the exact payload to the human, and require explicit approval first. Write permission has never been verified.
- Never print, log, or echo the credential file content.

## Audit workflow (proven, SKY-IPAM01)

1. Dump the verified collections into working-dir JSON; persist after each milestone.
2. Check discovery evidence: if `lastSeen` is epoch 1 everywhere / scanAgent off, phpIPAM holds NO activity data and is not an infallible source (master guide §5 warning).
3. Cross-check against Proxmox via MCP `mcp__proxmox_skynet__proxmox_get_container` / `_get_vm` (ip_addresses + hwaddr) and against GitHub docs (`/opt/skynet-repo`).
4. Confirm device identity only with converging evidence — IP, MAC, hostname AND evidence origin. Container name ≠ guest hostname ≠ hosted service; they need not match (e.g. CT `openwebui-clean` hosts the Open WebUI service).
5. No ICMP reply ≠ obsolete. A duplicate hostname may be different interfaces (LAN/WLAN) of the same device. A stopped guest is not obsolete — classify separately.
6. Audit findings are provisional: persist them in a dated report (SKY-IPAM01 → `research/SKY-IPAM01-CONCILIATION-20261217.md`); never promote them to permanent estate facts without later verification.

## Estate structure (stable reference)

- Sections: 1 Skynet (Oviedo, 192.168.0.0/24), 3 Trilinet (Gijon, 192.168.1.0/24). Gateways: MikrotikOvi (0.254), MikrotikJg (1.254).
- Cluster visible to the current MCP: single node `prxsky1`. The 0.192/27 services block belongs to a host outside the inventoriable scope (master guide attributes it to `prxovi1` — verify before relying on that name).

## Versionado

Repo copy: `skills/phpipam-management/SKILL.md`. Keep both copies in sync; mention the sync in the commit message.

> Estado: esta copia se versiona bajo la aprobación pendiente de la skill nativa de Hermes (pending 8a26d2ab, dic-2026). La copia del repo no autoriza por sí sola ningún acceso de escritura a phpIPAM.