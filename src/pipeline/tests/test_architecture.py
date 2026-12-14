import ast
from pathlib import Path

import pytest

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
SRC = ROOT / "src"
CORE = ["kernel", "privacy", "rules", "validate", "merge", "extract", "bundle/model.py"]
CLOCK_ADAPTER = SRC / "kernel" / "clock.py"
TIME_CALLS = {("time", "monotonic"), ("time", "time"), ("time", "perf_counter"), ("datetime", "now"), ("date", "today")}
TIME_CALLS |= {("datetime", "utcnow"), ("datetime", "today")}


def _core_files() -> list[Path]:
    files: list[Path] = []
    for part in CORE:
        path = SRC / part
        found = [path] if path.is_file() else sorted(path.rglob("*.py"))
        files += [f for f in found if "tests" not in f.relative_to(SRC).parts]
    return files


def _call_pair(node: ast.AST) -> tuple[str, str]:
    if not isinstance(node, ast.Attribute):
        return "", ""
    if isinstance(node.value, ast.Name):
        return node.value.id, node.attr
    if isinstance(node.value, ast.Attribute):
        return node.value.attr, node.attr
    return "", ""


def _direct_time(tree: ast.AST) -> list[str]:
    found: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module == "time":
            found += [f"from time import {a.name}" for a in node.names]
        pair = _call_pair(node)
        if pair in TIME_CALLS:
            found.append(".".join(pair))
    return found


@pytest.mark.req("R-M9")
def test_the_core_gets_time_only_from_the_clock_port() -> None:
    hits = {
        str(path.relative_to(SRC)): calls
        for path in _core_files()
        if path != CLOCK_ADAPTER and (calls := _direct_time(ast.parse(path.read_text(encoding="utf-8"))))
    }
    assert hits == {}


@pytest.mark.req("R-M9")
def test_the_time_gate_finds_each_form_of_a_direct_call() -> None:
    text = "import time\nfrom time import sleep\nfrom datetime import date, datetime\n"
    text += "a = time.monotonic()\nb = datetime.now()\nc = date.today()\nimport datetime as d\ne = d.datetime.now()\n"
    assert sorted(_direct_time(ast.parse(text))) == [
        "date.today",
        "datetime.now",
        "datetime.now",
        "from time import sleep",
        "time.monotonic",
    ]
