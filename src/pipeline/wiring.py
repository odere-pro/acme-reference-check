from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from opentelemetry.trace import TracerProvider

from bundle import Referral, load_bundle
from config import MODELS_PATH, ModelsConfig, fallback_model, load_models, pick_model, require_eval, select_model
from extract import PROMPT_PATH, PROMPT_VERSION, ExtractFailed, Extraction, extract, fence, load_prompt
from gateway import REMOTE_SHARE, TIME_LIMIT_S, ClientFactory, Gateway
from kernel import SYSTEM_CLOCK, Clock, Code
from merge import Finding, merge
from observe import event
from pipeline.contract import Output, Versions
from privacy import mask
from rules import CHECKLIST_PATH, RecordFact, Rules, load_rules, record_facts
from validate import validate

NO_MODEL = "none"
RULES_ONLY = "rules_only"
PROVIDER_ENV = "REFGAP_PROVIDER"
MODEL_ENV = "REFGAP_MODEL"
REFUSALS = frozenset({Code.PII_REFUSED, Code.HOST_REFUSED})


@dataclass(frozen=True)
class Deps:
    factory: ClientFactory
    checklist: Path = CHECKLIST_PATH
    models: Path = MODELS_PATH
    prompt: Path = PROMPT_PATH
    time_limit_s: float = TIME_LIMIT_S
    provider: str | None = None
    model: str | None = None
    tracer_provider: TracerProvider | None = None
    clock: Clock = SYSTEM_CLOCK


def selection_from(env: Mapping[str, str]) -> tuple[str | None, str | None]:
    return env.get(PROVIDER_ENV, "").strip() or None, env.get(MODEL_ENV, "").strip() or None


def preflight(deps: Deps, env: Mapping[str, str]) -> ModelsConfig:
    """Before the first check: the models file loads, the selected model is listed and its route key is set."""
    config = load_models(deps.models)
    name = select_model(config, deps.provider, deps.model, env)
    require_eval(config, name, PROMPT_VERSION)
    fallback = fallback_model(config, name) or "none"
    event("app_start", provider=config.models[name].route, model=name, fallback=fallback)
    return config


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


def _extract(gateway: Gateway, config: ModelsConfig, deps: Deps, names: list[str], referral: Referral) -> Extraction:
    """A remote model gets 60 % of the limit. On a fault the local default model gets the rest. A refusal stops."""
    clock = deps.clock
    deadline = clock.monotonic() + deps.time_limit_s
    masked = mask(referral.text, referral.identity).text
    prompt = load_prompt(deps.prompt)
    model = pick_model(config, deps.provider, deps.model)
    fallback = fallback_model(config, model)
    if fallback is None:
        return extract(gateway, model, names, masked, referral.identity, prompt, deadline - clock.monotonic(), clock)
    try:
        return extract(
            gateway, model, names, masked, referral.identity, prompt, deps.time_limit_s * REMOTE_SHARE, clock
        )
    except ExtractFailed as error:
        if error.code in REFUSALS:
            raise
        event("model_fallback", from_model=model, to_model=fallback, reason=error.code)
    return extract(gateway, fallback, names, masked, referral.identity, prompt, deadline - clock.monotonic(), clock)


def check(referral: Referral, rules: Rules, deps: Deps) -> Checked:
    """Run one check on a loaded referral. A model fault gives the rules-only result with `degraded: true`."""
    facts = record_facts(rules, referral)
    masked = mask(referral.text, referral.identity).text
    fenced = fence(masked)
    if not referral.text.strip():
        output = _output(referral, rules, _empty_text(rules, facts), NO_MODEL, False)
        return Checked(output, NO_MODEL, None, fenced, referral.patient_ref)
    config = load_models(deps.models)
    gateway = Gateway(config, deps.factory, deps.time_limit_s, deps.tracer_provider)
    try:
        result = _extract(gateway, config, deps, rules.names(), referral)
    except ExtractFailed as error:
        output = _output(referral, rules, merge(rules, facts, None), NO_MODEL, True)
        return Checked(output, RULES_ONLY, error.code, fenced, referral.patient_ref)
    findings = merge(rules, facts, validate(result.items, masked, terms=rules.terms()).items)
    output = _output(referral, rules, findings, result.model, False)
    return Checked(output, result.route, None, fenced, referral.patient_ref)


def run_check(bundle: Path, deps: Deps) -> Checked:
    rules = load_rules(deps.checklist)
    return check(load_bundle(bundle), rules, deps)
