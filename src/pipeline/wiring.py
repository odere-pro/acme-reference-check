from __future__ import annotations

import logging
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import cast

from opentelemetry.trace import TracerProvider

from bundle import Referral, load_bundle
from config import Attempt, DigestSource, ModelsConfig, RunConfig, attempts, breaker_policy, retry_policy, validate_run
from extract import PROMPT_VERSION, ExtractFailed, Extraction, extract, fence
from gateway import TIME_LIMIT_S, ClientFactory, Gateway, GatewayError
from kernel import SETUP_FAULTS, SYSTEM_CLOCK, Clock, Code
from merge import Finding, merge
from observe import event
from pipeline.contract import Output, Versions
from privacy import Identity, MaskedText, mask
from resilience import Breakers, CircuitOpen, CodeFault, Slots, State, Wait, first_good, retry
from resilience import Clock as Timer
from rules import RecordFact, Rules, record_facts
from validate import validate

NO_MODEL = "none"
RULES_ONLY = "rules_only"
REFUSALS = frozenset({Code.PII_REFUSED, Code.HOST_REFUSED})
STOPS = REFUSALS | SETUP_FAULTS
RETRY_TABLE: Mapping[Code, Wait] = MappingProxyType(
    {Code.BAD_SCHEMA: Wait.AT_ONCE, Code.MODEL_ERROR: Wait.BACKOFF, Code.CIRCUIT_OPEN: Wait.STOP}
)
BREAKER_FAULTS = frozenset({Code.TIME_OUT, Code.MODEL_ERROR})
MS_PER_S = 1000
MAX_TEXT_CHARS = 8000
WARM_UP_TEXT = "Synthetic warm-up text. Referral to cardiology for chest pain on effort."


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
    timer: Timer = SYSTEM_CLOCK
    breakers: Breakers | None = None
    model_off: bool = False
    slots: Slots | None = None
    digests: DigestSource | None = None


def preflight(deps: Deps, keys: Mapping[str, str]) -> None:
    config = deps.config
    name = deps.run.model
    validate_run(config, deps.run, keys, PROMPT_VERSION, deps.digests)
    chain = attempts(config, deps.run, deps.time_limit_s)
    fallback = chain[1].model if len(chain) > 1 else "none"
    event("app_start", provider=config.models[name].route, model=name, fallback=fallback)


def breaker_event(model: str, state: State) -> None:
    if state is State.OPEN:
        event("breaker_open", logging.WARNING, model=model)
    else:
        event("breaker_closed", model=model)


def warm_up(deps: Deps) -> bool:
    if deps.model_off:
        return True
    gateway = Gateway(deps.config, deps.factory, deps.time_limit_s, deps.tracer_provider, deps.slots)
    try:
        gateway.call(deps.run.model, mask(WARM_UP_TEXT).text)
    except GatewayError as error:
        return _warmed(deps, error.code)
    return _warmed(deps, Code.OK)


def _warmed(deps: Deps, outcome: Code) -> bool:
    event("warm_up", model=deps.run.model, outcome=outcome)
    return outcome is Code.OK


def is_ready(deps: Deps, warmed: bool) -> bool:
    if deps.model_off:
        return True
    breakers = deps.breakers
    return warmed and (breakers is None or breakers.get(deps.run.model).state is State.CLOSED)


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


def _classify(error: Exception) -> Wait:
    return RETRY_TABLE.get(error.code, Wait.STOP) if isinstance(error, ExtractFailed) else Wait.STOP


def _counts(error: Exception) -> bool:
    return isinstance(error, ExtractFailed) and error.code in BREAKER_FAULTS


def _stops(error: Exception) -> bool:
    return not isinstance(error, ExtractFailed) or error.code in STOPS


def _extract(gateway: Gateway, deps: Deps, names: list[str], masked: MaskedText, identity: Identity) -> Extraction:
    deadline = deps.clock.monotonic() + deps.time_limit_s
    chain = attempts(deps.config, deps.run, deps.time_limit_s)
    breakers = deps.breakers or Breakers(breaker_policy(deps.config), deps.timer, breaker_event)

    def step(attempt: Attempt) -> Callable[[], Extraction]:
        return lambda: _attempt(gateway, deps, breakers, attempt, deadline, names, masked, identity)

    def told(index: int, error: Exception) -> None:
        reason = cast(ExtractFailed, error).code
        event(
            "model_fallback",
            logging.WARNING,
            from_model=chain[index].model,
            to_model=chain[index + 1].model,
            reason=reason,
        )

    return first_good([step(attempt) for attempt in chain], _stops, told)


def _attempt(
    gateway: Gateway,
    deps: Deps,
    breakers: Breakers,
    attempt: Attempt,
    deadline: float,
    names: list[str],
    masked: MaskedText,
    identity: Identity,
) -> Extraction:
    timer = deps.timer
    end = timer.monotonic() + min(attempt.budget_s, deadline - deps.clock.monotonic())

    def call() -> Extraction:
        return extract(gateway, attempt.model, names, masked, deps.prompt, identity, end - timer.monotonic())

    def once() -> Extraction:
        try:
            return breakers.call(attempt.model, call, _counts)
        except CircuitOpen:
            raise ExtractFailed(Code.CIRCUIT_OPEN) from None

    def told(n: int, error: Exception, pause_s: float) -> None:
        reason = cast(ExtractFailed, error).code
        event(
            "model_retry",
            logging.WARNING,
            model=attempt.model,
            reason=reason,
            retry=n,
            wait_ms=round(pause_s * MS_PER_S),
        )

    return retry(once, retry_policy(deps.config), timer, _classify, end, told)


def _rules_only(referral: Referral, rules: Rules, facts: dict[str, RecordFact], code: Code, fenced: str) -> Checked:
    output = _output(referral, rules, merge(rules, facts, None), NO_MODEL, True)
    return Checked(output, RULES_ONLY, code, fenced, referral.patient_ref)


def check(referral: Referral, deps: Deps) -> Checked:
    rules = deps.rules
    facts = record_facts(rules, referral)
    masked = mask(referral.text, referral.identity).text
    fenced = fence(masked)
    if not referral.text.strip():
        output = _output(referral, rules, _empty_text(rules, facts), NO_MODEL, False)
        return Checked(output, NO_MODEL, None, fenced, referral.patient_ref)
    if deps.model_off:
        return _rules_only(referral, rules, facts, Code.MODEL_OFF, fenced)
    if len(masked) > MAX_TEXT_CHARS:
        return _rules_only(referral, rules, facts, Code.TEXT_TOO_LONG, fenced)
    gateway = Gateway(deps.config, deps.factory, deps.time_limit_s, deps.tracer_provider, deps.slots)
    try:
        result = _extract(gateway, deps, rules.names(), masked, referral.identity)
    except (ExtractFailed, CodeFault) as error:
        if isinstance(error, CodeFault):
            event("model_code_fault", logging.WARNING, error_type=error.kind)
        return _rules_only(referral, rules, facts, Code(error.code), fenced)
    findings = merge(rules, facts, validate(result.items, masked, terms=rules.terms()).items)
    output = _output(referral, rules, findings, result.model, False)
    return Checked(output, result.route, None, fenced, referral.patient_ref)


def run_check(bundle: Path, deps: Deps) -> Checked:
    return check(load_bundle(bundle), deps)
