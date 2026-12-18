---
name: npm-management
description: Manage Skynet Nginx Proxy Manager via its HTTPS REST API; writes require explicit operator approval.
---

# NPM management (Skynet)

## Connection and authentication

- NPM 2.17.1, native Community Scripts install, CT107 on prxovi1, 192.168.0.198. API base https://npm.pika.com.es/api/ (TLS verified from Hermes CT251).
- Dedicated standard user herminio@pika.com.es. Operator explicitly approved All Items visibility, Proxy Hosts Manage, Certificates and Access Lists View, Redirection/404/Streams Hidden. No global admin. This permits modifying existing production proxies: never do so without separate explicit approval.
- Use curl --max-time 15 -H @/root/.hermes/secrets/npm.header. Header file mode 0600 contains Authorization: Bearer JWT. Never read credentials into model context, echo, log, commit, or send via HTTP. Never bypass TLS validation.
- POST tokens with identity and secret returns token/expires or 2FA challenge. Current token expires 2026-12-19 00:13:08 UTC (roughly one day after issue). GET tokens authenticated refresh exists in installed source; actual renewal untested, SKY-NPM01 backlog. If expired or rejected stop and ask operator to renew securely. Do not retry passwords or invent credentials.
- Check HTTP status and JSON shape before interpreting data. Expected GET 200 for allowed resources, 403 for forbidden resources. Do not print full certificate or access-list payloads into logs; whitelist only needed fields.

## Verified inventory and endpoints

- GET nginx/proxy-hosts: 11 hosts; GET nginx/certificates: 9; GET nginx/access-lists: 1 after visibility widened. GET nginx/streams, users, settings returned 403 under prior Created Items Only; recheck if needed.
- Wildcard certificate *.pika.com.es ID 18 and access list Pika ID 1 observed; resolve by name/domain and verify current IDs and certificate validity before reuse. Access-list name does not prove LAN restriction. Inspect actual rules, deny behavior and source-IP handling; require evidence of external denial before considering an internal service protected.
- Installed API schemas are under /app/schema/paths/nginx/proxy-hosts/ on NPM CT107; create/update/delete endpoints exist in source but writes not yet verified. Obtain exact schema from operator or matching version source before proposing payload.

## Operational contract

- Read-only inventory allowed. Any POST/PUT/DELETE needs explicit approval of exact proposed operation/payload; never modify production hosts, access lists, certificates, users, global settings, router NAT/firewall as part of a new proxy task.
- Check requested FQDN is unique, backend reachable, intended protocol and port correct, and certificate valid. Internal DNS pointing at NPM is not an access boundary because ports 80/443 may be publicly forwarded. No public DNS changes or public exposure without separate explicit approval.
- Do not enable a new internal proxy until access restrictions are verified and approved. Prefer testing backend directly first. If unable to establish external denial, stop publication and report blocker.
- For approved creation, retain returned exact ID and verify configuration and HTTPS. Rollback only the proxy created for the task with explicit approval; do not overwrite or delete existing hosts.
- No direct SQLite access, SSH to NPM or bespoke MCP required. Document evidence, errors, pending actions and recovery procedure in GitHub; never commit secrets.
- Clean install: recreate dedicated account, approved permissions, HTTPS trust, protected credential provisioning, skill and verification. Token lifecycle must be resolved separately; do not assume permanent access.
