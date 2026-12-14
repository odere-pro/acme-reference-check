from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path

from opentelemetry.trace import TracerProvider

from bundle import Referral, load_bundle
from config import Attempt, ModelsConfig, RunConfig, attempts, validate_run
from extract import PROMPT_VERSION, ExtractFailed, Extraction, extract, fence
from gateway import TIME_LIMIT_S, ClientFactory, Gateway
from kernel import SYSTEM_CLOCK, Clock, Code
from merge import Finding, merge
from observe import event
from pipeline.contract import Output, Versions
from privacy import Identity, MaskedText, mask
from rules import RecordFact, Rules, record_facts
from validate import validate

NO_MODEL = "none"
RULES_ONLY = "rules_only"
REFUSALS = frozenset({Code.PII_REFUSED, Code.HOST_REFUSED})


@dataclass(frozen=True)
class Deps:
    factory: ClientFactory
    config: ModelsConfig
    rules: Rules
    prompt: str
    run: RunConfig
    time_limit_s: float = TIME_LIMIT_S
    tracer_provider: TracerProvider | None = None
    clock: Clock = SYSTEM_CLOCK


def preflight(deps: Deps, keys: Mapping[str, str]) -> None:
    """Before the first check: the selected model is listed and its route key is set."""
    config = deps.config
    name = deps.run.model
    validate_run(config, deps.run, keys, PROMPT_VERSION)
    chain = attempts(config, deps.run, deps.time_limit_s)
    fallback = chain[1].model if len(chain) > 1 else "none"
    event("app_start", provider=config.models[name].route, model=name, fallback=fallback)


def _empty_text(rules: Rules, facts: dict[str, RecordFact]) -> list[Finding]:
    findings = merge(rules, facts, None)
    return [f.model_copy(update={"status": "missing"}) if f.source == "rule" else f for f in findings]


@dataclass(frozen=True)
class Checked:
    output: Output
    route: str
    failure: str | None
    fenced: str
    patient_ref: str


def _output(referral: Referral, rules: Rules, findings: list[Finding], model: str, degraded: bool) -> Output:
    versions = Versions(rules=rules.version, prompt=PROMPT_VERSION, model=model)
    return Output(request_id=referral.request_id, degraded=degraded, findings=findings, versions=versions)


def _extract(gateway: Gateway, deps: Deps, names: list[str], masked: MaskedText, identity: Identity) -> Extraction:
    """Each attempt of the chain gets its budget inside the one limit. A refusal stops. A fault goes to the next."""
    clock = deps.clock
    deadline = clock.monotonic() + deps.time_limit_s
    chain = attempts(deps.config, deps.run, deps.time_limit_s)
    for attempt, following in pairwise(chain):
        try:
            return _attempt(gateway, deps, attempt, deadline, names, masked, identity)
        except ExtractFailed as error:
            if error.code in REFUSALS:
                raise
            event("model_fallback", from_model=attempt.model, to_model=following.model, reason=error.code)
    return _attempt(gateway, deps, chain[-1], deadline, names, masked, identity)


def _attempt(
    gateway: Gateway,
    deps: Deps,
    attempt: Attempt,
    deadline: float,
    names: list[str],
    masked: MaskedText,
    identity: Identity,
) -> Extraction:
    limit = min(attempt.budget_s, deadline - deps.clock.monotonic())
    return extract(gateway, attempt.model, names, masked, deps.prompt, identity, limit, deps.clock)


def check(referral: Referral, deps: Deps) -> Checked:
    """Run one check on a loaded referral. A model fault gives the rules-only result with `degraded: true`."""
    rules = deps.rules
    facts = record_facts(rules, referral)
    masked = mask(referral.text, referral.identity).text
    fenced = fence(masked)
    if not referral.text.strip():
        output = _output(referral, rules, _empty_text(rules, facts), NO_MODEL, False)
        return Checked(output, NO_MODEL, None, fenced, referral.patient_ref)
    config = deps.config
    gateway = Gateway(config, deps.factory, deps.time_limit_s, deps.tracer_provider)
    try:
        result = _extract(gateway, deps, rules.names(), masked, referral.identity)
    except ExtractFailed as error:
        output = _output(referral, rules, merge(rules, facts, None), NO_MODEL, True)
        return Checked(output, RULES_ONLY, error.code, fenced, referral.patient_ref)
    findings = merge(rules, facts, validate(result.items, masked, terms=rules.terms()).items)
    output = _output(referral, rules, findings, result.model, False)
    return Checked(output, result.route, None, fenced, referral.patient_ref)


def run_check(bundle: Path, deps: Deps) -> Checked:
    return check(load_bundle(bundle), deps)
