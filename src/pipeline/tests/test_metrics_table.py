import ast
from pathlib import Path

import pytest

from kernel import Code
from observe import step
from observe.metrics import MetricRow
from pipeline.service import METRICS_TABLE

pytestmark = pytest.mark.req("R-M10")

SRC = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file()) / "src"
CONSTANTS = {"EVENT": step.EVENT}
TOKEN_LABELS = frozenset(
    {
        "provider",
        "model",
        "fallback",
        "from_model",
        "to_model",
        "reason",
        "result",
        "route",
        "degraded",
        "outcome",
        "error_type",
        "action",
        "rules",
        "prompt",
    }
)


def _name(node: ast.expr) -> str:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "Code":
        return Code[node.attr].value
    if isinstance(node, ast.Name) and node.id in CONSTANTS:
        return CONSTANTS[node.id]
    raise AssertionError(f"event name is not a literal, a Code or a known constant: {ast.dump(node)}")


def _is_event(node: ast.Call) -> bool:
    func = node.func
    return (isinstance(func, ast.Name) and func.id == "event") or (
        isinstance(func, ast.Attribute) and func.attr == "event"
    )


def _sources() -> list[ast.AST]:
    return [ast.parse(p.read_text(encoding="utf-8")) for p in SRC.rglob("*.py") if "tests" not in p.parts]


def _event_names() -> set[str]:
    names: set[str] = set()
    for tree in _sources():
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and _is_event(node):
                names.add(_name(node.args[0]))
    return names


def test_no_code_imports_event_under_another_name() -> None:
    aliases = [
        alias.asname
        for tree in _sources()
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom)
        for alias in node.names
        if alias.name == "event" and alias.asname not in (None, "event")
    ]
    assert aliases == []


def test_each_event_in_the_code_has_one_row_and_each_row_has_an_event() -> None:
    names = _event_names()
    assert names
    assert names == set(METRICS_TABLE)


def test_each_label_is_on_the_closed_list_of_token_labels() -> None:
    labels = {label for row in METRICS_TABLE.values() for label in row.labels}
    assert all(isinstance(row, MetricRow) for row in METRICS_TABLE.values())
    assert labels <= TOKEN_LABELS


@pytest.mark.req("R-S2")
def test_the_model_call_row_sums_the_token_counts() -> None:
    assert METRICS_TABLE["model_call"].sums == ("in_tokens", "out_tokens")
