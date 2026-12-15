# OW05 — Office, multiuser access and operational consolidation
Date: 2026-12-15. Status: accepted for LAB/POC; OW06 joint acceptance pending.
Scope: native Open Terminal, no new custom office tools; no production security certification.

## Infrastructure
- CT260 skynet-office, Debian 13.6, unprivileged LXC, nesting=1, 4 cores, 8192 MiB RAM, 512 MiB swap, 32 GiB rootfs tank-sata03, 192.168.0.174/24, gateway .254.
- Native Open Terminal 0.19.2 in /opt/open-terminal/venv, service open-terminal.service, listener 192.168.0.174:8000. Root service provisions Linux accounts; actual commands executed as nonroot user accounts. Bearer credential stored in root-only /etc/open-terminal/service.env; no credentials recorded here.
- OPEN_TERMINAL_MULTI_USER=true, FILE_BROWSER_ROOT=home; browser, desktop, agents disabled. Office Python /opt/skynet-office/venv/bin/python; python-docx 1.2.0, openpyxl 3.1.5, python-pptx 1.0.2, pypdf 7.4.0, reportlab 5.1.3, pandas 3.1.2, matplotlib 3.11.2, Pillow 13.0.0. LibreOffice 26.8.3.1 and Poppler installed.
- CT257 Open WebUI 0.14.0: machine Skynet Office selected as default on skynet model, Machine feature on. Public access without public write permission. Hound and QMD MCP connections and Vision Bridge Tool also require independently shared access; Vision Bridge filter remains model-specific, not global. Model base qwen4-base and skynet shared. No native Web Search or Code Interpreter enabled on skynet.
- Prior OW02/03/04 checkpoints remain authoritative for Hound/QMD/Vision deployment.

## Functional evidence
- E1: nonroot shell in correct office container, LibreOffice present.
- E2 DOCX: generated and delivered native document with table, graph, header/footer; rendered five pages for visual checks. TOC field had no cached entries, graph pagination imperfect.
- E3 XLSX: generated and delivered 3 sheets, 60 records, 260 formula cells, 3 editable charts. Recalculated copy verified; original relied on recalculation on opening.
- E4 PPTX: generated six editable slides; initial display_file reported false, follow-up delivered existing file. Visual and factual quality not perfect.
- E5 DOCX edit/PDF: partial. Existing document amended and converted to PDF, delivered both after interruption. TOC update failed; agent looped through macros and attempted broad soffice process termination; no such process-wide operation should be used in a shared service. PDF pagination/font differences remain. Delivery status flag alone is insufficient to establish actual user-visible availability.
- E6: second user initially could not access model due to base ID containing spaces. Resolved via permanent Basalt service and stable alias qwen4-base. Separate Linux homes (mode 2770, respective own group); second user could create own marker and was denied access to first user's marker. Basic B-to-A separation only; shared /tmp remains a concern, not a complete isolation audit. Earlier search exposed name of a PDF in /tmp, no demonstrated reading of its contents.
- E7: Hermes provider custom:basalt-b15d default qwen4-base, context 65536, chat_completions. Native CLI oneshot answered stack/queue correctly, 0 tool calls, 9.821 s wall. Gateway/dashboard later observed active/enabled. Alias deployment details in DEPLOYMENT-BASALT-MODEL-ID-20261215.md (039bed822c5364138a7659f98a96354fdcec9b5f).
- E8 initial second-account Hound/QMD unavailable: agent fell back to curl and filesystem searches. Sharing model does not itself grant tool access. After sharing tools, export demonstrated Hound fetch/search (17.34 s), QMD query/get (14.08 s, ORA-01552 p.2204 exact source), and previously reviewed visual invocation via Vision Bridge. Tests were in one conversation, not isolated sessions. Hound returned official version table; recovered after 404 via search. QMD retrieved exact full text. Image quality is deferred to research, not guaranteed by integration success.
- E9 prompt regression: general question 0 tools (8.39 s); V$UNDOSTAT (17.91 s) selected correct definition ranked third, ignored TEMPUNDOSTAT, got full source pp.2277–2279; PostgreSQL 15 EOL (6.58 s) corrected incompatible fetch arguments and obtained source evidence. Excel delivered by user as XLSX; negative ORA-99999 test previously graded partial (no fabricated cause/action, overbroad search and overstatement of absence noted). Prior conversation assessment 4 PASS / 1 PARTIAL; not exhaustive model certification. Some tests shared one conversation. Exact absence of a code cannot be inferred merely from retrieval failure.

## System prompt
Original and candidate complete prompts versioned:
- OW05-SYSTEM-PROMPT-20261215-v1.md, commit 8b30960984b8e3374184914124fa1ef662e3eb54.
- OW05-SYSTEM-PROMPT-20261215-v2.md, commit a6f5e0c7b8aca5aa03331d8ee40eecccaa9678c7.
V2 applied via UI, no SQLite writes. Read-only SQLite check returned 4809 chars, 4884 bytes, 47 lines, SHA256 5ddd050d84edce798d802f357e5e73b2828170045c04eded3f98f8c3aaea0425, all five v2 markers present. HTTP tcpdump marker-only check from .166 to .164:8134 showed all five including final instruction, twice. No observed tail truncation on transmission. Not a byte-for-byte wire comparison or proof of internal engine handling. contextBreakdown.system reported 766 both before and after revision; do not treat as authoritative. V2 accepted for POC; no further prompt edits without reviewing and replacing full prompt, preserving previous revision and regression evidence.

## OW05-F1 final observed state
All eight services active AND enabled:
- CT250 skynet-inference.service (Basalt B15-D, stable alias qwen4-base)
- CT251 hermes-gateway.service, hermes-dashboard.service, skynet-qmd-mcp.service
- CT253 vision-lfm.service
- CT257 open-webui.service
- CT259 donsetch-mcp.service
- CT260 open-terminal.service
All CT250/251/253/257/259/260 onboot=1. No service restart or GPU reload in F1. No startup ordering configured in displayed output; cold boot recovery not tested. No destructive changes to other CTs/VMs.

## Deferred / deployment backlog
- Clean documented reinstall after current roadmap, not before OW06. Inventory old containers, stale model connections, Hermes provider/MCP profiles, experimental research services, and verify dependency ownership before retiring anything; CT251 hosts operational QMD.
- Avoid public write permissions; include non-admin checks for all model/tool/machine resources. Scope temporary files to user homes and assess old shared /tmp leftovers without deleting indiscriminately. Prompt guidance is not OS enforcement.
- Office fidelity (TOC, PDF layout, fonts, native document validation) and delivery confirmation remain improvement opportunities; no new custom tools now.
- QMD ingestion/admission/MinerU deferred; user alone adds source documentation for now.
- Visual model comparison deferred to VIS-RESEARCH-BACKLOG-20261215.md. No model replacement now.
- Future Skynet DBA/Central: dedicated terminal environment, Oracle Instant Client/SQL*Plus, connection inventory, wallets and read-only accounts; autonomous discovery/reporting to Excel, no prewritten task-specific SQL recipes; no rollout yet.
- Next: OW06 integrated Skynet Chat acceptance, then Hermes Personal OPO. Research and Central/DBA later. No need to rerun all individual benchmarks.
