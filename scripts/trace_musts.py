from __future__ import annotations

import argparse
import ast
import os
import re
import sys
from pathlib import Path

MUST_ROW = re.compile(r"^\|\s*(R-M\d+)\s*\|", re.MULTILINE)
SPEC_PATH = Path("spec/02-compiled-spec.md")
SKIP_PARTS = frozenset({".venv", "node_modules", ".git", "__pycache__"})
MARK_NAME = "pytestmark"


def musts(text: str) -> list[str]:
    return list(dict.fromkeys(MUST_ROW.findall(text)))


def _is_req(node: ast.AST) -> bool:
    func = node.func if isinstance(node, ast.Call) else None
    return isinstance(func, ast.Attribute) and func.attr == "req" and ast.unparse(func.value).endswith("mark")


def _ids(node: ast.AST) -> set[str]:
    found: set[str] = set()
    for call in ast.walk(node):
        if isinstance(call, ast.Call) and _is_req(call):
            found |= {arg.value for arg in call.args if isinstance(arg, ast.Constant) and isinstance(arg.value, str)}
    return found


def _module_ids(tree: ast.Module) -> set[str]:
    found: set[str] = set()
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == MARK_NAME for t in node.targets):
            found |= _ids(node.value)
    return found


def _tests(body: list[ast.stmt], prefix: str, inherited: set[str]) -> list[tuple[str, set[str]]]:
    found: list[tuple[str, set[str]]] = []
    for node in body:
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef) and node.name.startswith("test"):
            marks = inherited.union(*(_ids(d) for d in node.decorator_list))
            found.append((prefix + node.name, marks))
        elif isinstance(node, ast.ClassDef) and node.name.startswith("Test"):
            marks = inherited.union(*(_ids(d) for d in node.decorator_list))
            found += _tests(node.body, f"{prefix}{node.name}::", marks)
    return found


def _test_files(root: Path) -> list[Path]:
    found: list[Path] = []
    for folder, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_PARTS and not d.startswith("."))
        found += [Path(folder, name) for name in sorted(files) if name.startswith("test_") and name.endswith(".py")]
    return found


def trace(spec: Path, root: Path) -> dict[str, list[str]]:
    found: dict[str, list[str]] = {must: [] for must in musts(spec.read_text(encoding="utf-8"))}
    for path in _test_files(root):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        place = path.relative_to(root).as_posix()
        for name, marks in _tests(tree.body, f"{place}::", _module_ids(tree)):
            for must in marks & found.keys():
                found[must].append(name)
    return found


def _line(must: str, tests: list[str]) -> str:
    if not tests:
        return f"{must}: no test"
    noun = "test" if len(tests) == 1 else "tests"
    return f"{must}: {len(tests)} {noun}: {', '.join(tests)}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="List each Must of the spec with its tests.")
    parser.add_argument("--spec", type=Path, default=SPEC_PATH)
    parser.add_argument("--root", type=Path, default=Path())
    args = parser.parse_args(argv)
    found = trace(args.spec, args.root)
    for must, tests in found.items():
        print(_line(must, tests))
    missing = sum(not tests for tests in found.values())
    print(f"trace: {len(found)} Musts, {missing} with no test")
    return 1 if missing or not found else 0


if __name__ == "__main__":
    sys.exit(main())
