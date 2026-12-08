# Skynet Agent V1.1 — Integration baseline

Date: 2026-12-08 CET

## Status

Integration validated end to end.
Agent reliability benchmark pending.

## Confirmed defects

### 1. Missing interleaved reasoning

Open WebUI Provider Default omitted reasoning_content
when forwarding assistant tool calls and tool results.

Changing the OpenAI connection Provider to llama.cpp
restored reasoning_content, verified by HTTP capture.

This corrects a transport defect but does not independently
prove the cause of every previous hallucination.

### 2. Truncated system prompt

The intended V1.1 prompt contained 3862 characters.
SQLite and HTTP showed only 2343 characters.

The missing text was restored through model JSON
export/import, changing only params.system in the export.

The exact origin of the original truncation was not isolated.

Integrity subsequently verified in SQLite and HTTP.

## Mandatory procedure for future prompt changes

- Version the complete system prompt in Git.
- Prefer model JSON export/import over long editor pastes.
- Compare model JSON before and after the edit.
- Verify stored prompt length and SHA256.
- Verify effective HTTP request before benchmarking.
- Never assume that visible UI settings are effective.

## llama.cpp audit

Build b12413, commit dd099a6bf.

Relevant fixes included in local source:
- 93cf736a8: Gemma4 parser refactoring.
- 1c2adc75f: tool calls during thought.

Actual request rendered using /apply-template.
Reasoning and MCP responses were present.

No parser failure observed in the tested request.
No engine update or template modification performed.

## Preserved baseline

Gemma 4 26B A4B Q8_0.
Official sampling defaults unchanged.
Thinking enabled.
MTP enabled.
Native function calling.
Persistent Haystack MCP.
Skynet Tecnico V2.1 unchanged.

## Remaining limitations

- Autonomous scope expansion without authorization.
- Incomplete citations in some answers.
- Unsupported auxiliary technical claims.
- Reliability across different technical products.
- Multi-turn context and reasoning retention.
- No guarantee against hallucinations.

## Next milestone: AR01

Automated end-to-end reliability benchmark.

8 case families, 5 repetitions each.
40 initial scenario executions.

Case families:
1. Documented error.
2. Missing exact identifier.
3. Unavailable product version.
4. Insufficient evidence.
5. False technical premise.
6. Log analysis and documentary research.
7. General query without tools.
8. Multi-turn investigation.

Requirements:
- Real Open WebUI model profile.
- Real MCP tools and retrieval.
- Sequential execution.
- Resumable results.
- Independent semantic evaluation.
- Preserve full tool traces and final responses.
- No credentials in Git.
- Verify effective configuration before each run.

First validate one automated smoke test.
Do not start the full run until API execution matches UI behavior.

No further web integration or sampling optimization until
the initial reliability baseline has been evaluated.
