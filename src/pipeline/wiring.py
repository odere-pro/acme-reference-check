from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from bundle import Referral, load_bundle
from config import CHECKLIST_PATH, MODELS_PATH, load_models
from extract import PROMPT_PATH, PROMPT_VERSION, extract, load_prompt
from gateway import TIME_LIMIT_S, ClientFactory, Gateway
from merge import Finding, merge
from pipeline.contract import Output, Versions
from privacy import mask
from rules import CHECKLIST_PATH, RecordFact, Rules, load_rules, record_facts
from validate import validate

NO_MODEL = "none"


@dataclass(frozen=True)
class Deps:
    factory: ClientFactory
    checklist: Path = CHECKLIST_PATH
    models: Path = MODELS_PATH
    prompt: Path = PROMPT_PATH
    time_limit_s: float = TIME_LIMIT_S


def _empty_text(rules: Rules, facts: dict[str, RecordFact]) -> list[Finding]:
    findings = merge(rules, facts, None)
    return [f.model_copy(update={"status": "missing"}) if f.source == "rule" else f for f in findings]


def check(referral: Referral, rules: Rules, deps: Deps) -> Output:
    """Run one check on a loaded referral."""
    facts = record_facts(rules, referral)
    model = NO_MODEL
    if not referral.text.strip():
        findings = _empty_text(rules, facts)
    else:
        masked = mask(referral.text, referral.identity).text
        gateway = Gateway(load_models(deps.models), deps.factory, deps.time_limit_s)
        result = extract(gateway, rules.names(), masked, referral.identity, load_prompt(deps.prompt))
        findings = merge(rules, facts, validate(result.items, masked).items)
        model = result.model
    versions = Versions(rules=rules.version, prompt=PROMPT_VERSION, model=model)
    return Output(request_id=referral.request_id, degraded=False, findings=findings, versions=versions)


def run_check(bundle: Path, deps: Deps) -> Output:
    rules = load_rules(deps.checklist)
    return check(load_bundle(bundle), rules, deps)
