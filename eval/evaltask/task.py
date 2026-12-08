from __future__ import annotations

import asyncio
import os
import time
from dataclasses import dataclass
from pathlib import Path

from devkit_evals.calls import Traced, traced
from devkit_evals.cases import Case
from devkit_evals.selection import Selection

from bundle import Referral, load_bundle
from config import ModelEntry, Route, load_models
from extract import PROMPT_PATH, PROMPT_VERSION, parse
from gateway import ClientFactory, ModelClient
from gateway.clients import real_factory
from merge import Finding, merge
from pipeline.contract import Output
from pipeline.wiring import Deps, check
from rules import CHECKLIST_PATH, Rules, load_rules, record_facts
from validate import collapse

__all__ = ["PROMPT_VERSION", "Recording", "make_factory", "run_check", "run_rules_only"]

ROOT = Path(__file__).resolve().parents[2]
MODELS = ROOT / "models.yaml"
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

    def complete(self, text: str) -> str:
        started = time.monotonic()
        try:
            reply: str = self.inner.complete(text)
        except Exception:
            self.calls.append(Call(self.model, _ms(started), None, degraded=True))
            raise
        self.calls.append(Call(self.model, _ms(started), reply))
        return reply


def _ms(started: float) -> int:
    return int((time.monotonic() - started) * 1000)


def _one_model(selection: Selection) -> str:
    if len(selection.refs) != 1:
        raise ValueError("the eval task runs one model; give --model")
    return str(selection.refs[0])


def _selected_factory(model: str, calls: list[Call]) -> ClientFactory:
    config = load_models(MODELS)
    entry = config.models[model]
    route = config.routes[entry.route]
    inner = make_factory()

    def make(name: str, _entry: ModelEntry, _route: Route) -> ModelClient:
        return Recording(inner(model, entry, route), model, calls)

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


def _output(findings: list[Finding], degraded: bool, before: list[int], after: list[int]) -> dict[str, object]:
    statuses = {f.element: f.status for f in findings}
    return {"statuses": statuses, "degraded": degraded, "quotes_before": before, "quotes_after": after}


def _load(case: Case) -> tuple[Referral, Rules]:
    return load_bundle(ROOT / str(case.bundle)), load_rules(CHECKLIST_PATH)


def _check(case: Case, model: str) -> Traced:
    calls: list[Call] = []
    referral, rules = _load(case)
    deps = Deps(_selected_factory(model, calls), checklist=CHECKLIST_PATH, models=MODELS, prompt=PROMPT_PATH)
    checked = check(referral, rules, deps)
    body = _body(checked.fenced)
    result: Output = checked.output
    findings = result.findings
    output = _output(findings, result.degraded, _quotes_before(calls, body), _quotes_after(findings, body))
    return traced(output, *list(calls))


async def run_check(case: Case, selection: Selection) -> Traced:
    model = _one_model(selection)
    return await asyncio.to_thread(_check, case, model)


async def run_rules_only(case: Case) -> dict[str, object]:
    referral, rules = _load(case)
    findings = merge(rules, record_facts(rules, referral), None)
    return _output(findings, False, [0, 0], [0, 0])
