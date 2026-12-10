import ast
import re
from pathlib import Path

import pytest

pytestmark = pytest.mark.req("R-M4")

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
SRC = ROOT / "src"
DOOR = SRC / "gateway"
BANNED = frozenset({"pydantic_ai", "openai", "anthropic", "httpx", "requests"})
URL = re.compile(r"https?://")
GATEWAY_URL = "https://ai-gateway.acme.example/v1"


def _imports(tree: ast.AST) -> set[str]:
    names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            names.add(node.module.split(".")[0])
    return names


def bypasses(src: Path, door: Path) -> list[str]:
    """A model library or a model host outside the gateway is a second door to a model."""
    found: list[str] = []
    for path in sorted(src.rglob("*.py")):
        if path.is_relative_to(door):
            continue
        text = path.read_text(encoding="utf-8")
        rel = path.relative_to(src).as_posix()
        found += [f"{rel}: import {name}" for name in sorted(_imports(ast.parse(text)) & BANNED)]
        found += [f"{rel}: url" for _ in URL.finditer(text)]
    return found


def test_no_model_door_outside_the_gateway() -> None:
    assert bypasses(SRC, DOOR) == []


def test_a_planted_bypass_is_found(tmp_path: Path) -> None:
    door = tmp_path / "gateway"
    door.mkdir()
    (door / "clients.py").write_text(f"import openai\nHOST = '{GATEWAY_URL}'\n", encoding="utf-8")
    tool = tmp_path / "litool"
    tool.mkdir()
    (tool / "fetch.py").write_text(f"from httpx import post\nHOST = '{GATEWAY_URL}'\n", encoding="utf-8")

    assert bypasses(tmp_path, door) == ["litool/fetch.py: import httpx", "litool/fetch.py: url"]
