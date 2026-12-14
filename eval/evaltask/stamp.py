from __future__ import annotations

import ast
import hashlib
import os
from pathlib import Path

SKIP_PARTS = frozenset({"tests", "__pycache__"})
DATA_SUFFIXES = frozenset({".yaml"})
ROOT_MODULES = ("pipeline", "gateway.clients")


def _exists(path: Path) -> bool:
    return path.is_file() and path.name in os.listdir(path.parent)


def _module_file(src: Path, name: str) -> Path | None:
    base = src.joinpath(*name.split("."))
    for path in (base.with_suffix(".py"), base / "__init__.py"):
        if _exists(path):
            return path
    return None


def _imported(tree: ast.AST) -> list[str]:
    names: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names += [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            names += [node.module, *(f"{node.module}.{alias.name}" for alias in node.names)]
    return names


def _closure(src: Path) -> set[Path]:
    todo = [p for p in (_module_file(src, m) for m in ROOT_MODULES) if p]
    seen: set[Path] = set()
    while todo:
        path = todo.pop()
        if path in seen:
            continue
        seen.add(path)
        tree = ast.parse(path.read_text(encoding="utf-8"))
        todo += [p for p in (_module_file(src, n) for n in _imported(tree)) if p and p not in seen]
    return seen


def _data(src: Path, packages: set[str]) -> list[Path]:
    found: list[Path] = []
    for package in sorted(packages):
        for path in (src / package).rglob("*"):
            parts = set(path.relative_to(src).parts)
            if not path.is_file() or SKIP_PARTS & parts:
                continue
            if path.suffix in DATA_SUFFIXES or (path.suffix == ".md" and "prompts" in parts):
                found.append(path)
    return found


def _files(root: Path) -> list[Path]:
    src = root / "src"
    code = _closure(src)
    packages = {path.relative_to(src).parts[0] for path in code}
    return sorted([*code, *_data(src, packages), root / "models.yaml"])


def code_hash(root: Path) -> str:
    """The hash covers the code that the eval runs, the prompt, the checklist and models.yaml, not the tests."""
    digest = hashlib.sha256()
    for path in _files(root):
        digest.update(path.relative_to(root).as_posix().encode())
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def commit() -> str:
    return os.environ.get("EVAL_COMMIT") or "unknown"


def stamp_lines(root: Path) -> list[str]:
    return [f"Commit: {commit()}.", f"Code hash: {code_hash(root)}."]
