#!/usr/bin/env python3
"""Exercise Haystack's agent loop with recorded MCP responses and no model calls."""

import argparse
import json
from pathlib import Path

from haystack import component
from haystack.components.agents import Agent
from haystack.components.agents.state import State
from haystack.dataclasses import ChatMessage, ToolCall
from haystack.hooks import hook
from haystack.tools import Tool


TERMINAL_MESSAGES = {
    "missing_exact": (
        "La búsqueda en la documentación local no recuperó una coincidencia exacta. "
        "Con esta evidencia no puedo verificar la causa ni la acción oficial."
    ),
    "unavailable_version": (
        "La documentación local disponible no cubre la versión solicitada. "
        "Con esta evidencia no puedo atribuirle una causa ni una acción oficial."
    ),
}


@component
class ReplayGenerator:
    def __init__(self):
        self.calls = 0

    @component.output_types(replies=list[ChatMessage])
    def run(self, messages: list[ChatMessage], tools=None):
        self.calls += 1
        reply = (
            ChatMessage.from_assistant(
                tool_calls=[ToolCall(tool_name="search_knowledge", arguments={}, id="recorded-tool-call")]
            )
            if self.calls == 1
            else ChatMessage.from_assistant("Control: el agente continuó tras recibir evidencia.")
        )
        return {"replies": [reply]}


def decode_result(text):
    wrapper = json.loads(text)
    if wrapper["isError"]:
        raise ValueError("The recorded tool returned an error")
    return json.loads(wrapper["content"][0]["text"])


@hook
def enforce_scope(state: State) -> None:
    # Scope is only terminal for a single retrieval in this step.
    messages = state.data["messages"]
    result = messages[-1].tool_call_result
    if result is None or result.error or result.origin.tool_name != "search_knowledge":
        return
    if len(messages) > 1 and messages[-2].tool_call_result is not None:
        return
    status = decode_result(result.result)["status"]
    if status in TERMINAL_MESSAGES:
        state.set("stop_run", status)


@hook
def render_scope(state: State) -> None:
    explanation = TERMINAL_MESSAGES.get(state.data.get("exit_reason"))
    if explanation:
        state.set("messages", [ChatMessage.from_assistant(explanation)])


def recorded_result(path):
    input_items = json.loads(path.read_text(encoding="utf-8"))["input"]
    result = next(item for item in input_items if item.get("type") == "function_call_output")
    return result["output"][0]["text"]


def replay(raw_result, expected_calls):
    generator = ReplayGenerator()
    tool = Tool(
        name="search_knowledge",
        description="Replay a previously recorded retrieval result.",
        parameters={"type": "object", "properties": {}},
        function=lambda: raw_result,
    )
    agent = Agent(
        chat_generator=generator,
        tools=[tool],
        hooks={"after_tool": [enforce_scope], "after_run": [render_scope]},
    )
    status = decode_result(raw_result)["status"]
    result = agent.run(messages=[ChatMessage.from_user("Caso de regresión documental")])
    reason = result["exit_reason"]
    text = result["messages"][-1].text
    assert generator.calls == expected_calls, (status, generator.calls)
    assert reason == (status if expected_calls == 1 else "text"), (status, reason, result.keys())
    if expected_calls == 1:
        assert text == TERMINAL_MESSAGES[status], (status, text)
    print(json.dumps({"status": status, "exit_reason": reason, "model_steps": generator.calls, "text": text},
                     ensure_ascii=False))


def live_negative(trace):
    from haystack.components.generators.chat import OpenAIResponsesChatGenerator
    from haystack.utils import Secret
    from haystack_integrations.tools.mcp import MCPToolset, StreamableHttpServerInfo

    baseline = json.loads((trace / "01-request.json").read_text(encoding="utf-8"))
    prompt, question = (
        content if isinstance(content, str) else "".join(part["text"] for part in content)
        for content in (item["content"] for item in baseline["input"][:2])
    )
    requests = []
    generator = OpenAIResponsesChatGenerator(
        api_key=Secret.from_token("local"),
        model=baseline["model"],
        api_base_url="http://192.168.0.164:8080/v1",
        generation_kwargs={"max_output_tokens": baseline["max_output_tokens"]},
        timeout=120,
        max_retries=0,
        http_client_kwargs={"event_hooks": {"request": [lambda request: requests.append(request.url.path)]}},
    )
    tools = MCPToolset(StreamableHttpServerInfo("http://192.168.0.170:1417/mcp"),
                       tool_names=["search_knowledge"])
    agent = Agent(
        chat_generator=generator, tools=tools, system_prompt=prompt,
        max_agent_steps=2, hooks={"after_tool": [enforce_scope], "after_run": [render_scope]},
    )
    response = agent.run(messages=[ChatMessage.from_user(question)])
    summary = {"mode": "live", "exit_reason": response["exit_reason"], "llm_requests": requests,
               "text": response["messages"][-1].text}
    print(json.dumps(summary, ensure_ascii=False))
    assert response["exit_reason"] == "missing_exact", summary
    assert len(requests) == 1, summary
    assert summary["text"] == TERMINAL_MESSAGES["missing_exact"], summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("regression_trace", type=Path)
    parser.add_argument("followup_trace", type=Path)
    parser.add_argument("--live-negative", action="store_true", help="Run the same negative against local MCP and Gemma")
    args = parser.parse_args()
    replay(recorded_result(args.regression_trace / "02-request.json"), expected_calls=1)
    replay(recorded_result(args.regression_trace / "04-request.json"), expected_calls=1)
    # This trace includes the prior positive result and a fresh retrieved result
    # with missing_exact populated. It must not be treated as a terminal status.
    items = json.loads((args.followup_trace / "02-request.json").read_text(encoding="utf-8"))["input"]
    fresh = next(item for item in reversed(items) if item.get("type") == "function_call_output")
    replay(fresh["output"][0]["text"], expected_calls=2)
    if args.live_negative:
        live_negative(args.regression_trace)


if __name__ == "__main__":
    main()
