# Basalt model identifier — deployment requirement

Date: 2026-12-15. Origin: OW05-E6 multiuser validation.

## Observed failure and resolution

Basalt B15-D originally advertised `Qwen4-35B-A3B UD-Q4_K_XL MTP vision`. Open WebUI could use it as administrator but could not register the base model with spaces. Public access updates returned HTTP 422; nonadmin chat returned Model not found with `reason=base_model_unregistered`.

The local Basalt CLI documents `--alias`, but the actual installed version rejects combining it with `--config`: `--config: --alias is not supported when using a config file`. The validated solution is to set `"alias": "qwen4-base"` inside the model entry in the JSON `models` array. The original model and inference settings were preserved. Do not infer native vision support from the original name: this endpoint advertises text only.

## Reinstallation checklist

- Configure stable ID `qwen4-base` at the inference server before connecting clients. Use identifiers without spaces; preserve the ID across model replacements when compatible.
- CT250: validated config `/root/skynet-lab/b15d-operational.json`, service `/etc/systemd/system/skynet-inference.service`, executable `/opt/basalt-ada/bin/basalt serve --config /root/skynet-lab/b15d-operational.json --max-running 1 --health-loading 503`. Service created and running; automatic start not yet enabled at this checkpoint.
- Verify `/health` reports loaded true and `/v1/models` reports the intended ID. Port 8134; context 65536; INT8 KV; DFlash2; spec 8; unchanged B15-D settings. Original JSON retained for rollback.
- CT257 Open WebUI: register `qwen4-base` as base model with appropriate read access (Public for this trusted POC), point `skynet` to it; hide base from selector if desired. Preserve custom model prompt, tools, filters and settings. Do not disable model access control.
- CT251 Hermes: provider `basalt-b15d`, base URL `http://192.168.0.164:8134/v1`, model and models key both `qwen4-base`. Updated two references and restarted gateway/dashboard; actual Hermes generation test remains pending. Preserve all unrelated settings.
- CT260 Open Terminal: public use access, public write access disabled; independent of model ACL. OW05-E6B verified second nonroot user has own home, can create own file, and cannot read first user's test file. Both homes mode 2770. This is basic POC validation, not comprehensive isolation certification.

## Clean installation backlog

User wants to clean up and reinstall in an orderly fashion. Treat this as a separate planned consolidation after current acceptance, not authorization to delete or reinstall now. Inventory 2026-12-15: CT250 inference; CT251 Hermes + operational QMD; CT253 vision; CT257 clean Open WebUI; CT259 Hound/DonSeTch (host name forage); CT260 office. Other CTs: 102 SearXNG running, 252 old Open WebUI stopped, 255 Haystack running, 256 TEI running, 900 Hermes test stopped. VM254 RAGFlow stopped, VM258 Codex running. VMs100/103/205 outside current intervention. Preserve QMD and any needed data/configuration before retiring or rebuilding CT251. Review dependencies, pinned versions, backup/export and repeatable install steps, then validate replacements before retiring old instances. No destructive changes in this checkpoint.
