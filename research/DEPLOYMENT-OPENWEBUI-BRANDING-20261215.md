# Open WebUI branding — backup for clean installation

Date: 2026-12-15. Cosmetic follow-up after OW06 acceptance; no inference or tool configuration changes.

## Incident and recovery
CT257 Open WebUI retained skynet-splash.gif (656370 bytes) and skynet-avatar.png (441085 bytes) in both package static directories. Both installed loader.js copies were empty; frontend/index.html still referenced /static/loader.js. Original loader retained at /opt/skynet-branding/loader.js (3567 bytes). Restored it to both static directories. User confirmed recovery. An Open WebUI package update is a plausible cause, not proven.

Original loader displays capybara splash for 5960 ms with 350 ms fade and 10 s fallback, replaces default avatar and changes matching Koldo greeting to Hello, Human. The prank-final script was not restored.

## Host backup
User confirmed backup listing on prxsky1:
/root/skynet-deployment/branding/
- loader.js
- skynet-splash.gif
- skynet-avatar.png
- restore-branding.sh (executable)
- SHA256SUMS

Total approximately 1.1 MB. This is outside the LXCs, not an off-host backup. Binary assets remain on Proxmox and are not included in this Git commit.

Observed matching hashes of the two installed asset copies before backup:
- skynet-splash.gif: 257ccb2363077512d77fddbeff840f51544cd96cc63e314a82a447824a9cf7fd
- skynet-avatar.png: c06c96f54b3c02aeadcb079b84b4be37b4c6bc2f7514dd1726e6a38f9f5d9876

## Clean install / update procedure
After installing Open WebUI, check that the target container is running and uses the expected venv /opt/open-webui-venv, and that frontend/index.html still loads /static/loader.js. From Proxmox:
```bash
cd /root/skynet-deployment/branding
sha256sum -c SHA256SUMS
./restore-branding.sh 257
```
Replace 257 with the new container ID if needed. Script checks manifest, resolves installed open_webui package location through the target venv Python, pushes three assets to static and frontend/static, mode 0644. It has been created but not independently exercised against a new installation. Verify served loader and graphic assets and browser splash after a hard refresh. Recheck compatibility after upgrades; do not assume future versions retain the same static layout. No automatic patching service added. Preserve host backup during cleanup.
