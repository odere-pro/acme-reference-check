from __future__ import annotations

import asyncio
import json
import os
import tempfile
import time
from dataclasses import dataclass
from functools import cache
from pathlib import Path

import yaml
from devkit_evals.calls import Traced, traced
from devkit_evals.cases import Case
from devkit_evals.selection import Selection

from bundle.adapter import load_bundle
from config import ModelEntry, ModelsConfig, Route, RunConfig, load_models
from config.files import load_prompt, load_rules
from extract import PROMPT_PATH, PROMPT_VERSION, parse
from gateway import ClientFactory, Completion, ModelClient
from gateway.clients import real_factory
from kernel import SYSTEM_CLOCK
from merge import Finding, merge
from pipeline import NO_MODEL, Deps, Output, Versions, render
from pipeline import run_check as pipeline_check
from rules import CHECKLIST_PATH, record_facts
from validate import collapse

__all__ = ["PROMPT_VERSION", "Recording", "make_factory", "one_model_config", "run_check", "run_rules_only"]

ROOT = Path(__file__).resolve().parents[2]
MODELS = ROOT / "models.yaml"
TIMER = SYSTEM_CLOCK
FENCE_OPEN = "<untrusted_referral>\n"
FENCE_CLOSE = "\n</untrusted_referral>"


def make_factory() -> ClientFactory:
    return real_factory(os.environ)


@dataclass(frozen=True)
class Call:
    model: str
    latency_ms: int
    reply: str | None
    degraded: bool = False
    input_tokens: int = 0
    output_tokens: int = 0


class Recording:
    def __init__(self, inner: ModelClient, model: str, calls: list[Call]) -> None:
        self.inner = inner
        self.host: str = inner.host
        self.model = model
        self.calls = calls

    def complete(self, text: str, timeout_s: float) -> str | Completion:
        started = time.monotonic()
        try:
            reply = self.inner.complete(text, timeout_s)
        except Exception:
            self.calls.append(Call(self.model, _ms(started), None, degraded=True))
            raise
        done = reply if isinstance(reply, Completion) else Completion(reply)
        self.calls.append(Call(self.model, _ms(started), done.text, False, done.in_tokens, done.out_tokens))
        return reply


def _ms(started: float) -> int:
    return int((time.monotonic() - started) * 1000)


def _one_model(selection: Selection) -> str:
    if len(selection.refs) != 1:
        raise ValueError("the eval task runs one model; give --model")
    return str(selection.refs[0])


@cache
def _models_copy(model: str) -> Path:
    raw = yaml.safe_load(MODELS.read_text(encoding="utf-8"))
    entry = raw["models"][model]
    route = {**raw["routes"][entry["route"]], "default_model": model}
    copy = {**raw, "routes": {entry["route"]: route}, "models": {model: entry}}
    path = Path(tempfile.mkdtemp(prefix="eval-models-")) / "models.yaml"
    path.write_text(yaml.safe_dump(copy, sort_keys=False), encoding="utf-8")
    return path


def one_model_config(model: str) -> ModelsConfig:
    return load_models(_models_copy(model))


def _recording_factory(calls: list[Call]) -> ClientFactory:
    inner = make_factory()

    def make(name: str, entry: ModelEntry, route: Route) -> ModelClient:
        return Recording(inner(name, entry, route), name, calls)

    return make


def _body(fenced: str) -> str:
    return collapse(fenced.removeprefix(FENCE_OPEN).removesuffix(FENCE_CLOSE))


def _quotes_before(calls: list[Call], body: str) -> list[int]:
    for call in calls:
        try:
            answer = parse(call.reply or "")
        except ValueError:
            continue
        quotes = [collapse(i.quote) for i in answer.items if i.status != "missing" and i.quote]
        return [sum(q in body for q in quotes), len(quotes)]
    return [0, 0]


def _quotes_after(findings: list[Finding], body: str) -> list[int]:
    quotes = [collapse(f.evidence) for f in findings if f.source == "ai" and f.evidence]
    return [sum(q in body for q in quotes), len(quotes)]


def _result(output: Output, before: list[int], after: list[int]) -> dict[str, object]:
    return {"output": json.loads(render(output)), "quotes_before": before, "quotes_after": after}


def _check(case: Case, model: str) -> Traced:
    calls: list[Call] = []
    copy = _models_copy(model)
    route = load_models(copy).models[model].route
    deps = Deps(
        _recording_factory(calls),
        load_models(copy),
        load_rules(CHECKLIST_PATH),
        load_prompt(PROMPT_PATH),
        RunConfig(route, model),
        clock=TIMER,
    )
    checked = pipeline_check(ROOT / str(case.bundle), deps)
    body = _body(checked.fenced)
    findings = checked.output.findings
    result = _result(checked.output, _quotes_before(calls, body), _quotes_after(findings, body))
    return traced(result, *list(calls))


async def run_check(case: Case, selection: Selection) -> Traced:
    model = _one_model(selection)
    return await asyncio.to_thread(_check, case, model)


async def run_rules_only(case: Case) -> dict[str, object]:
    referral, rules = load_bundle(ROOT / str(case.bundle)), load_rules(CHECKLIST_PATH)
    findings = merge(rules, record_facts(rules, referral), None)
    versions = Versions(rules=rules.version, prompt=PROMPT_VERSION, model=NO_MODEL)
    output = Output(request_id=referral.request_id, degraded=False, findings=findings, versions=versions)
    return _result(output, [0, 0], [0, 0])
