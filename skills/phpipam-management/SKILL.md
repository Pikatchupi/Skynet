---
name: phpipam-management
description: Use when managing phpIPAM (Skynet). Read-only audits; writes need approval.
---

# phpIPAM management (Skynet)

phpIPAM REST API 1.9.1 for the Skynet estate. App id `herminio`.

## Connection

- Base URL: `https://ipadm.pika.com.es/api/herminio/`
- Auth: header file, never inline, never logged: `curl -s -H @/root/.hermes/secrets/phpipam.header <URL>`
- DNS normally resolves (to 192.168.0.198, the NPM). If resolution fails, add `--resolve ipadm.pika.com.es:443:192.168.0.198`.
- Tokens (if dynamic auth is ever used) expire after 6 h and reset on each successful request; check `GET user/token_expires/`. Requires `url_rewrite` on the server.
- Never print or log the credential file content.

## Key endpoints (GET)

- `sections/`, `subnets/`, `devices/`, `addresses/all/` — full inventory dumps.
- `addresses/search_hostname/{name}/`, `addresses/search_mac/{mac}/`, `addresses/first_free/{subnetId}/`, `subnets/{id}/usage/`, `subnets/overlapping/{subnet}/`, `subnets/cidr/{subnet}/` — lookups.
- Devices: `devices/{id}/subnets/`, `devices/{id}/addresses/`, `devices/search/{string}/`.
- Write ops exist (POST/PATCH/DELETE on sections/subnets/addresses/devices) — see approval rule below.

## Approval rule (mandatory)

- Read-only GETs: proceed freely as part of audits.
- ANY write (POST/PATCH/DELETE), including creating/editing addresses or subnets: STOP and present the exact payload to the human for explicit approval first. Do not assume write permission works — it has never been verified.
- Never run discovery/scan endpoints without approval (they modify state and lastSeen).

## Audit workflow (proven, SKY-IPAM01)

1. Dump `sections/`, `subnets/`, `devices/`, `addresses/all/` into a working dir JSON.
2. Note: `lastSeen` may be epoch 1 everywhere and scanAgent off — then phpIPAM has NO activity evidence; do not treat it as infallible (guide §5 warning).
3. Cross-check against Proxmox via MCP tools `mcp__proxmox_skynet__proxmox_get_container` / `_get_vm` (ip_addresses + hwaddr) and against GitHub docs (`/opt/skynet-repo`, remote alias `github-skynet`).
4. Match on IP first, then MAC, then hostname. Stopped guests are NOT obsolete — classify separately.
5. Persist evidence JSON + report; commit report to the Skynet repo (research/).

## Estate facts (dic-2026)

- Sections: 1 Skynet (Oviedo, 192.168.0.0/24), 3 Trilinet (Gijon, 192.168.1.0/24). Gateways: MikrotikOvi (0.254), MikrotikJg (1.254).
- prxsky1 guests use 192.168.0.160/27 (IA) and 0.96/27; services 0.192/27 live on prxovi1 (not inventoriable via current MCP).
- Known pitfalls found by SKY-IPAM01: 0.254 misnamed as Gijon router; stale records 0.161/0.162; duplicate hostnames in 1.144/28; most AI-block IPs unregistered. See report `research/SKY-IPAM01-CONCILIATION-20261217.md`.

## Versionado

Copia de este skill en el repo: `skills/phpipam-management/SKILL.md`. Origen funcional: skill nativa de Hermes (perfil default, categoría infrastructure). Cambios en cualquiera de las dos copias deben replicarse en la otra y mencionarse en el commit.