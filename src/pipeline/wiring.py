from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from opentelemetry.trace import TracerProvider

from bundle import Referral, load_bundle
from config import MODELS_PATH, ModelsConfig, load_models, require_keys
from extract import PROMPT_PATH, PROMPT_VERSION, ExtractFailed, extract, fence, load_prompt
from gateway import TIME_LIMIT_S, ClientFactory, Gateway
from merge import Finding, merge
from observe import event
from pipeline.contract import Output, Versions
from privacy import mask
from rules import CHECKLIST_PATH, RecordFact, Rules, load_rules, record_facts
from validate import validate

NO_MODEL = "none"
RULES_ONLY = "rules_only"
ROLE = "extract"
CHAIN_ENV = "REFGAP_CHAIN"


@dataclass(frozen=True)
class Deps:
    factory: ClientFactory
    checklist: Path = CHECKLIST_PATH
    models: Path = MODELS_PATH
    prompt: Path = PROMPT_PATH
    time_limit_s: float = TIME_LIMIT_S
    chain: str | None = None
    tracer_provider: TracerProvider | None = None


def chain_from(env: Mapping[str, str]) -> str | None:
    return env.get(CHAIN_ENV, "").strip() or None


def preflight(deps: Deps, env: Mapping[str, str]) -> ModelsConfig:
    """Before the first check: the models file loads, the chosen chain exists and each route key is set."""
    config = load_models(deps.models)
    names = config.role_models(ROLE, deps.chain)
    require_keys(config, ROLE, deps.chain, env)
    routes = sorted({config.models[name].route for name in names})
    event("app_start", chain=deps.chain or "none", primary=names[0], routes=len(routes))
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


def check(referral: Referral, rules: Rules, deps: Deps) -> Checked:
    """Run one check on a loaded referral. A model fault gives the rules-only result with `degraded: true`."""
    facts = record_facts(rules, referral)
    masked = mask(referral.text, referral.identity).text
    fenced = fence(masked)
    if not referral.text.strip():
        output = _output(referral, rules, _empty_text(rules, facts), NO_MODEL, False)
        return Checked(output, NO_MODEL, None, fenced, referral.patient_ref)
    gateway = Gateway(load_models(deps.models), deps.factory, deps.time_limit_s, deps.tracer_provider)
    try:
        result = extract(gateway, rules.names(), masked, referral.identity, load_prompt(deps.prompt), deps.chain)
    except ExtractFailed as error:
        output = _output(referral, rules, merge(rules, facts, None), NO_MODEL, True)
        return Checked(output, RULES_ONLY, error.code, fenced, referral.patient_ref)
    findings = merge(rules, facts, validate(result.items, masked).items)
    output = _output(referral, rules, findings, result.model, False)
    return Checked(output, result.route, None, fenced, referral.patient_ref)


def run_check(bundle: Path, deps: Deps) -> Checked:
    rules = load_rules(deps.checklist)
    return check(load_bundle(bundle), rules, deps)
