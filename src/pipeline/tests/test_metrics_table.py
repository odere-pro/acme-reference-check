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


def _name(node: ast.expr) -> str:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "Code":
        return Code[node.attr].value
    if isinstance(node, ast.Name) and node.id in CONSTANTS:
        return CONSTANTS[node.id]
    raise AssertionError(f"event name is not a literal, a Code or a known constant: {ast.dump(node)}")


def _event_names() -> set[str]:
    names: set[str] = set()
    for path in SRC.rglob("*.py"):
        if "tests" in path.parts:
            continue
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "event":
                names.add(_name(node.args[0]))
    return names


def test_each_event_in_the_code_has_one_row_and_each_row_has_an_event() -> None:
    names = _event_names()
    assert names
    assert names == set(METRICS_TABLE)


def test_no_row_has_a_free_id_as_a_label() -> None:
    labels = {label for row in METRICS_TABLE.values() for label in row.labels}
    assert all(isinstance(row, MetricRow) for row in METRICS_TABLE.values())
    assert not labels & {"request_id", "patient_ref", "in_hash", "out_hash", "user"}
