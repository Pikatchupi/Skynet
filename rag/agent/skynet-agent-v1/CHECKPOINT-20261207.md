# Skynet Agent V1.0 - Functional milestone

Date: 2026-12-07

## Status

Functional candidate validated through Open WebUI.
General reliability regression remains pending.

## Architecture

- Open WebUI: CT257
- Gemma 4 26B A4B IT Q8_0: CT250
- Haystack / Hayhooks / OpenSearch: CT255
- TEI / BGE-M3: CT256
- Existing technical RAG V2.1 remains unchanged.
- MCP uses an independent Hayhooks service.

## MCP integration

- Endpoint: http://192.168.0.170:1417/mcp
- Protocol: MCP Streamable HTTP
- Connection ID: skynet-knowledge
- Tool: search_knowledge
- Runtime deployment disabled.
- systemd service: hayhooks-mcp.service
- Service active and enabled.
- Authentication: none, laboratory environment.

## Open WebUI model

- Name: Skynet Agent
- ID: skynet-agent
- Base: Gemma 4 26B A4B IT Q8_0
- Function calling: Native
- Max tokens: 8192
- Built-in file tools enabled.
- External tool: Skynet Knowledge
- Knowledge collections: none.
- File preloading disabled.
- System prompt stored alongside this checkpoint.

## Validated capabilities

- Autonomous selection of MCP documentation tool.
- Query generation preserving product, version and error code.
- Analysis of a 1.38 MB log containing 20000 lines.
- Autonomous regex-based error extraction.
- Sequential use of file tools and MCP.
- Correct retrieval of protected technical evidence.
- Documentation-based explanation of ORA-01552.
- Read-only diagnostic suggestions.
- Persistent MCP service smoke test: PASS, 85.59 ms.
- All six retrieved source IDs match the combined log test.
- Original V2.1 code integrity verified.
- Python dependency check: PASS.

## Important findings

Without the system prompt, Gemma produced an incorrect
explanation of ORA-01552 without consulting documentation.

With explicit tool instructions, MCP worked correctly.

With the new system prompt, Gemma autonomously selected
MCP and corrected its initial assumptions using evidence.

Combined file and documentation research is functional.

## Limitations

- General tool-routing reliability not yet established.
- Citation filenames and page numbers are not always included.
- Partial confusion between ASSM and automatic undo management.
- Root cause must remain conditional until diagnosed.
- Complementary documentation retrieval needs validation.
- Multiple errors and long investigations remain untested.
- Missing evidence and unavailable versions require regression.
- System prompts do not guarantee tool invocation.
- MCP outage and cancellation handling require validation.
- Web research is not integrated into this profile yet.

## Next steps

1. Regression testing of Skynet Agent.
2. General chat without unnecessary tool calls.
3. File analysis without unnecessary documentation retrieval.
4. Unknown error and unavailable version tests.
5. Multiple errors and follow-up investigation.
6. Documentation fidelity and read-only SQL verification.
7. Native web research integration and source validation.
8. Real supervised technical investigations.

## Future improvements - low priority

Laboratory hardening, not a current blocker:

- Restrict MCP port 1417 access.
- MCP authentication.
- Automated Open WebUI profile exports.
- Additional configuration and dependency backups.
- Security hardening.

## Preservation

Do not modify the validated V2.1 baseline.
Preserve existing untracked experimental evidence.
Prioritize reliability over inference speed.
Evaluate Qwen4 and performance optimizations later.
