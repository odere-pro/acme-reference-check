import re
from pathlib import Path
from typing import Any

import pytest
import yaml

from config import load_models
from config.files import load_rules
from extract.step import PROMPT_VERSION
from observe.metrics import PREFIX
from pipeline.meters import METRICS_TABLE

pytestmark = pytest.mark.req("R-M10")

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
RUNBOOK = ROOT / "docs" / "runbook.md"
ALERTS = ROOT / "ops" / "alerts.yaml"
EXPECTED = "expected:"
ASSUMPTION = " `[Assumption]`"
INCIDENT = "docs/runbook.md#incident-path"
NONE = "none"


def _alarms() -> dict[str, dict[str, str]]:
    text = RUNBOOK.read_text(encoding="utf-8").split("## Alert table", 1)[1].split("\n## ", 1)[0]
    rows = [line for line in text.splitlines() if line.startswith("| ")][1:]
    found = {}
    for row in rows:
        name, field, _, severity, receiver = (cell.strip() for cell in row.strip("|").split("|"))
        found[name] = {"field": field, "severity": severity, "receiver": receiver.removesuffix(ASSUMPTION)}
    return found


def _rules() -> list[dict[str, Any]]:
    groups = yaml.safe_load(ALERTS.read_text(encoding="utf-8"))["groups"]
    return [rule for group in groups for rule in group["rules"]]


def _emitted() -> dict[str, str]:
    names: dict[str, str] = {}
    for event, row in METRICS_TABLE.items():
        names[f"{PREFIX}{event}"] = f"{PREFIX}{event}".replace(".", "_") + "_total"
        names.update({f"{PREFIX}{event}.{s}": f"{PREFIX}{event}.{s}".replace(".", "_") + "_total" for s in row.sums})
        if row.histogram:
            name = f"{PREFIX}{event}.{row.histogram}"
            names[name] = name.replace(".", "_") + "_milliseconds_bucket"
    return names


def _rule(alarm: str) -> dict[str, Any]:
    return next(rule for rule in _rules() if rule["annotations"]["alarm"] == alarm)


def test_each_alarm_with_a_code_source_has_exactly_one_rule() -> None:
    named = [rule["annotations"]["alarm"] for rule in _rules()]
    coded = [name for name, alarm in _alarms().items() if not alarm["field"].startswith(EXPECTED)]
    assert sorted(named) == sorted(coded)
    assert len(coded) == len(set(coded))


def test_each_rule_has_the_severity_and_the_receiver_of_its_alarm() -> None:
    alarms = _alarms()
    for rule in _rules():
        alarm = alarms[rule["annotations"]["alarm"]]
        assert rule["labels"] == {"severity": alarm["severity"].lower(), "receiver": alarm["receiver"]}


def test_each_rule_reads_only_metrics_that_the_code_emits() -> None:
    emitted = _emitted()
    known = set(emitted.values())
    for rule in _rules():
        metrics = rule["annotations"]["metrics"].split()
        assert all(name in emitted and emitted[name] in rule["expr"] for name in metrics)
        assert set(re.findall(r"refgap_\w+", rule["expr"])) <= known


def test_each_rule_names_the_incident_path_of_the_runbook() -> None:
    assert "## Incident path" in RUNBOOK.read_text(encoding="utf-8").splitlines()
    assert {rule["annotations"]["runbook_url"] for rule in _rules()} == {INCIDENT}


def test_the_versions_rule_names_the_versions_of_this_release() -> None:
    expr = _rule("Versions in use")["expr"]
    config = load_models(ROOT / "models.production.yaml")
    models = sorted(route.default_model or "" for route in config.routes.values())
    assert f'rules!~"{load_rules().version}|{NONE}"' in expr
    assert f'prompt!="{PROMPT_VERSION}"' in expr
    assert f'model!~"{"|".join(models)}|{NONE}"' in expr
