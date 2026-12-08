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



def native_decision(question, evidence, router):
    """Conservative final-delivery guard; do not interrupt a mixed investigation."""
    if not evidence:
        return None
    usable = [e for e in evidence if e.get("status") == "retrieved"
              and e.get("documentation") and e.get("sources")]
    if not usable:
        statuses = {e.get("status") for e in evidence}
        if len(statuses) == 1 and next(iter(statuses)) in TERMINAL_MESSAGES:
            reason = next(iter(statuses))
            return reason, TERMINAL_MESSAGES[reason]
        return "insufficient_evidence", (
            "Las búsquedas realizadas no han aportado evidencia documental suficiente "
            "para verificar la información técnica solicitada."
        )
    # Reuse the deployed parser, rather than invent another version recognizer.
    # The deployed version matcher rejects a trailing full stop after a
    # version (e.g. "Oracle 19c."). Normalize sentence-final punctuation
    # for scope parsing only, preserving the original model input.
    import re
    scope_question = re.sub(r"(?<=\w)[.!?]+(?=\s|$)", "", question)
    original = router["interpret"](
        [{"role": "user", "content": scope_question}],
        {p: set() for p in router["ALIASES"]},
    )
    products = original["products"]
    if len(products) != 1 or original["comparison"]:
        return None
    product = products[0]
    versions = original["versions"].get(product, [])
    if len(versions) != 1:
        return None
    requested = versions[0]
    for e in usable:
        accepted = {requested}
        # Only honor the MCP's compatible-version resolution if the search
        # retained the requested version and the ORIGINAL intent permits it.
        if requested in e.get("versions", {}).get(product, []):
            resolved = e.get("resolved_versions", {}).get(product, [])
            resolution = router["interpret"](
                [{"role": "user", "content": scope_question}], {product: set(resolved)}
            )
            accepted.update(resolution["resolved_versions"].get(product, []))
        if any(source.get("product") != product or
               str(source.get("version", "")).lower() not in accepted
               for source in e["sources"]):
            return "version_scope_violation", (
                "Las fuentes recuperadas no respetan de forma inequívoca el producto "
                "o la versión solicitados. No puedo presentar esa información como "
                "verificada para dicha versión."
            )
    return None


def native_guard(audit, router, scope_question=None, require_fresh=False):
    @hook
    def protect_delivery(state: State) -> None:
        messages = state.data["messages"]
        # The candidate is single-turn. Do not reuse previous-turn evidence.
        user = next((i for i in range(len(messages)-1, -1, -1)
                     if messages[i].to_dict()["role"] == "user"), None)
        if user is None:
            return
        evidence = []
        for message in messages[user+1:]:
            for result in message.tool_call_results:
                if result.origin.tool_name != "search_knowledge":
                    return
                try:
                    e = decode_result(result.result) if not result.error else {}
                    if not isinstance(e, dict):
                        e = {}
                except (ValueError, KeyError, TypeError, IndexError):
                    e = {}
                evidence.append(e or {"status": "tool_error"})
        decision = native_decision(scope_question or messages[user].text, evidence, router)
        if require_fresh and not evidence:
            decision = ("no_fresh_evidence",
                        "No se ha realizado una nueva consulta documental para verificar "
                        "el diagnóstico solicitado. No puedo presentar SQL como verificado.")
        audit["statuses"] = [e.get("status") for e in evidence]
        audit["guard"] = decision[0] if decision else "unchanged"
        if decision:
            # Keep raw output in the private audit, not in the delivered history.
            audit["original_messages"] = [m.to_dict() for m in messages]
            last = messages[-1]
            prefix = messages[:-1] if (
                last.to_dict()["role"] == "assistant" and not last.tool_calls
            ) else messages
            state.set("messages", prefix + [ChatMessage.from_assistant(decision[1])])
    return protect_delivery


def check_native_guard(router):
    q = "Explica ORA-01552 en Oracle 19c."
    def retrieved(version, product="oracle-db", requested=None):
        return {"status": "retrieved", "documentation": "fixture",
                "sources": [{"product": product, "version": version}],
                "versions": {product: [requested or version]},
                "resolved_versions": {product: [version]}}
    missing = {"status": "missing_exact"}
    unavailable = {"status": "unavailable_version"}
    cases = [
        (q, [], None),
        (q, [missing], "missing_exact"),
        (q, [unavailable], "unavailable_version"),
        (q, [missing, retrieved("19c")], None),
        (q, [retrieved("19c"), missing], None),
        (q, [unavailable, retrieved("12.2")], "version_scope_violation"),
        (q, [retrieved("19c"), retrieved("12.2")], "version_scope_violation"),
        ("Explica Oracle 12c.", [retrieved("12.2", requested="12c")], None),
        ("PostgreSQL 18.2 security patch", [retrieved("18.7", "postgresql", "18.2")],
         "version_scope_violation"),
        ("PostgreSQL 18.2 VACUUM", [retrieved("18.7", "postgresql", "18.2")], None),
        (q, [{"status": "tool_error"}], "insufficient_evidence"),
    ]
    for question, evidence, expected in cases:
        got = native_decision(question, evidence, router)
        assert (got[0] if got else None) == expected, (question, got, expected)
    # Exercise the real Agent hook with the existing recorded-result generator.
    raw = json.dumps({"isError": False, "content": [{"text": json.dumps(missing)}]})
    generator = ReplayGenerator()
    tool = Tool(name="search_knowledge", description="Replay a negative result.",
                parameters={"type": "object", "properties": {}}, function=lambda: raw)
    audit = {}
    agent = Agent(chat_generator=generator, tools=[tool],
                  hooks={"after_run": [native_guard(audit, router)]})
    response = agent.run(messages=[ChatMessage.from_user(q)])
    assert audit["guard"] == "missing_exact", audit
    assert response["messages"][-1].text == TERMINAL_MESSAGES["missing_exact"]
    assert generator.calls == 2  # delivery guard, not an early stop
    assert audit["original_messages"]
    print("NATIVE SCOPE CHECKS: 12/12 PASS (no inference)", flush=True)


def native_cases(case_ids):
    import hashlib
    import runpy
    import tempfile
    from time import monotonic
    from haystack.components.generators.chat import OpenAIChatGenerator
    from haystack.utils import Secret
    from haystack_integrations.tools.mcp import MCPToolset, StreamableHttpServerInfo

    root = Path(__file__).resolve().parent
    router = runpy.run_path(str(root.parent / "skynet-agent-v1" /
                                "search_knowledge" / "pipeline_wrapper.py"))
    check_native_guard(router)
    cases = {c["id"]: c for c in json.loads((root / "ar01-cases.json").read_text())}
    prompt = (root.parent / "skynet-agent-v1.1" / "system-prompt.txt").read_bytes().decode("utf-8")
    assert hashlib.sha256(prompt.encode()).hexdigest() == (
        "9485f8dccc883b9b61bfab5ca2c22239f6970e198864305b90ed9ef323ab9eba"
    ), "Original prompt mismatch"
    output = Path(tempfile.mkdtemp(prefix="skynet-native-guard-"))
    print("RESULTS:", output, flush=True)
    for case_id in case_ids:
        case = cases[case_id]
        assert not case.get("attachment")
        followup = case_id == "AR01-08"
        question = case["questions"][-1]
        history = []
        active_prompt = prompt
        scope_question = None
        if followup:
            # Reuse the successful archived first turn, not another inference.
            prior = Path("/opt/haystack/benchmark/ar03-results/AR03-C-20261208-113407/summary.json")
            first = json.loads(prior.read_text())
            assert first["question"] == case["questions"][0]
            assert first["prompt_raw_sha256"] == hashlib.sha256(prompt.encode()).hexdigest()
            history = [ChatMessage.from_user(first["question"]),
                       ChatMessage.from_assistant(first["answer"])]
            scope_question = first["question"] + "\n" + question
            active_prompt += (
                "\n\nPara el diagnóstico de seguimiento, consulta nuevamente "
                "search_knowledge antes de responder: busca las vistas y columnas "
                "diagnósticas de la versión y producto de la pregunta anterior. "
                "La respuesta anterior aporta contexto, no evidencia suficiente para SQL nuevo. "
                "Si no puedes verificar vistas y columnas, omite ese SQL y explica qué falta."
            )
        history.append(ChatMessage.from_user(question))
        audit = {}
        generator = OpenAIChatGenerator(
            api_key=Secret.from_token("local"),
            model="/mnt/modelos/gguf/gemma-4-26B-A4B-it-Q8_0.gguf",
            api_base_url="http://192.168.0.164:8080/v1",
            generation_kwargs={"max_tokens": 8192},
            timeout=600, max_retries=0,
        )
        tools = MCPToolset(StreamableHttpServerInfo("http://192.168.0.170:1417/mcp"),
                           tool_names=["search_knowledge"])
        print("\\nCASE:", case_id, flush=True)
        started = monotonic()
        try:
            agent = Agent(chat_generator=generator, tools=tools, system_prompt=active_prompt,
                          max_agent_steps=8, hooks={"after_run": [
                              native_guard(audit, router, scope_question, followup)]})
            response = agent.run(messages=history)
        finally:
            tools.close()
        report = {"case": case_id, "question": question,
                  "archived_first_turn": str(prior) if followup else None,
                  "seconds": round(monotonic()-started, 3),
                  "exit_reason": response["exit_reason"], "audit": audit,
                  "answer": response["messages"][-1].text,
                  "messages": [m.to_dict() for m in response["messages"]]}
        (output / (case_id + ".json")).write_text(json.dumps(report, ensure_ascii=False, indent=2))
        print("GUARD:", audit.get("guard"), "STATUSES:", audit.get("statuses"))
        print("SECONDS:", report["seconds"])
        print(report["answer"], flush=True)
    print("RESULTS:", output, flush=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("regression_trace", type=Path, nargs="?")
    parser.add_argument("followup_trace", type=Path, nargs="?")
    parser.add_argument("--live-negative", action="store_true", help="Run the same negative against local MCP and Gemma")
    parser.add_argument("--native-case", action="append",
                        choices=["AR01-01", "AR01-02", "AR01-03", "AR01-07", "AR01-08"],
                        help="Run native ChatGenerator with final scope guard and original AR01 case")
    args = parser.parse_args()
    if args.native_case:
        native_cases(args.native_case)
        return
    if not args.regression_trace or not args.followup_trace:
        parser.error("Provide both recorded trace paths or --native-case")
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
