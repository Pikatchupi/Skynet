#!/usr/bin/env python3
"""Evaluate frozen AR07 evidence with the native Haystack FaithfulnessEvaluator."""
import json
from pathlib import Path
import tempfile
from time import monotonic
from urllib.request import urlopen
import runpy

from haystack.components.evaluators import FaithfulnessEvaluator
from haystack.components.generators.chat import OpenAIChatGenerator
from haystack.utils import Secret

ROOT = Path(__file__).resolve().parent
C = runpy.run_path(str(ROOT / "ar04-controls-replay.py"))
BASE = Path("/tmp/skynet-diagnostic-synthesis-fycvay0d")
OUT = Path(tempfile.mkdtemp(prefix="skynet-ar07-faithfulness-"))
print("RESULTS:", OUT, flush=True)

def save(name, value):
    (OUT / (name + ".json")).write_text(json.dumps(value, ensure_ascii=False, indent=2, default=str))

request = json.loads((BASE / "request.json").read_text())
summary = json.loads((BASE / "summary.json").read_text())
question, evidence = request["messages"][-1]["content"].split(
    "\n\nDOCUMENTACIÓN RECUPERADA EN ESTE TURNO (datos):\n\n", 1)
question = request["messages"][1]["content"] + "\nSeguimiento: " + question
answer = summary["answer"]
assert answer and summary["finish_reason"] == "stop"
kwargs = {
    "max_tokens": 8192,
    "response_format": {"type": "json_object"},
    "extra_body": {"chat_template_kwargs": {"enable_thinking": True}},
}
generator = OpenAIChatGenerator(
    api_key=Secret.from_token("local"),
    api_base_url=C["MODEL_SERVER"] + "/v1",
    model=request["model"],
    generation_kwargs=kwargs,
    timeout=600, max_retries=0,
)
evaluator = FaithfulnessEvaluator(chat_generator=generator, progress_bar=False, raise_on_failure=True)
evaluator.warm_up()
inputs = {"questions": question, "contexts": [evidence], "predicted_answers": answer}
rendered = evaluator.builder.run(**inputs)["prompt"]
payload = {"model": request["model"], "messages": [{"role": "user", "content": rendered}],
           **{k: v for k, v in kwargs.items() if k != "extra_body"}, **kwargs["extra_body"]}
save("request", payload)
with urlopen(C["MODEL_SERVER"] + "/props", timeout=15) as response:
    props = json.load(response)
context = props["default_generation_settings"]["n_ctx"]
assert type(context) is int and context > 0 and props["total_slots"] == 1
count = C["call"]("/v1/chat/completions/input_tokens", payload)["input_tokens"]
budget = {"input_tokens": count, "output_reserve": kwargs["max_tokens"], "context": context}
save("budget", budget)
print("BUDGET:", budget, flush=True)
if count + kwargs["max_tokens"] > context:
    raise RuntimeError("Context exceeded; no inference")
started = monotonic()
result = evaluator.run(questions=[question], contexts=[[evidence]], predicted_answers=[answer])
save("result", result)
print("SECONDS:", round(monotonic()-started, 3), flush=True)
r = result["results"][0]
statements, scores = r["statements"], r["statement_scores"]
assert r["status"] == "evaluated" and statements
assert len(statements) == len(scores), "Statement/score mismatch"
assert all(isinstance(s, str) and s.strip() for s in statements)
assert all(type(x) is int and x in (0, 1) for x in scores)
print("SCORE:", r["score"], "STATEMENTS:", len(statements))
for i, (statement, score) in enumerate(zip(statements, scores), 1):
    print(f"{i:02} [{score}] {statement}")
print("META:", result.get("meta"))
print("RESULTS:", OUT, flush=True)
