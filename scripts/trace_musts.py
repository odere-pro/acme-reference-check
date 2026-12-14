from __future__ import annotations

import argparse
import ast
import os
import re
import sys
from pathlib import Path

MUST_ROW = re.compile(r"^\|\s*(R-M\d+)\s*\|", re.MULTILINE)
ID_ROW = re.compile(r"^\|\s*([A-Z]+-[A-Z]+\d+)\s*\|", re.MULTILINE)
SPEC_PATH = Path("spec/02-compiled-spec.md")
BRIEF_PATH = Path("spec/01-requirements.md")
INTENT_LINE = re.compile(r"^- \*\*Intent signed off:\*\*(.*)$", re.MULTILINE)
MUST_ID = re.compile(r"\bR-M\d+\b")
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


def _marked_tests(root: Path) -> list[tuple[str, set[str]]]:
    found: list[tuple[str, set[str]]] = []
    for path in _test_files(root):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        found += _tests(tree.body, f"{path.relative_to(root).as_posix()}::", _module_ids(tree))
    return found


def unknown_marks(id_files: list[Path], root: Path) -> list[tuple[str, str]]:
    defined = {found for path in id_files for found in ID_ROW.findall(path.read_text(encoding="utf-8"))}
    return [(mark, name) for name, marks in _marked_tests(root) for mark in sorted(marks - defined)]


def trace(spec: Path, root: Path) -> dict[str, list[str]]:
    found: dict[str, list[str]] = {must: [] for must in musts(spec.read_text(encoding="utf-8"))}
    for name, marks in _marked_tests(root):
        for must in marks & found.keys():
            found[must].append(name)
    return found


def intent_report(text: str) -> str:
    all_musts = musts(text)
    line = INTENT_LINE.search(text)
    signed = set(MUST_ID.findall(line.group(1))) if line else set()
    waiting = [must for must in all_musts if must not in signed]
    head = f"trace: intent signed off for {len(all_musts) - len(waiting)} of {len(all_musts)} Musts"
    return f"{head}; not signed off: {', '.join(waiting)}" if waiting else head


def _line(must: str, tests: list[str]) -> str:
    if not tests:
        return f"{must}: no test"
    noun = "test" if len(tests) == 1 else "tests"
    return f"{must}: {len(tests)} {noun}: {', '.join(tests)}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="List each Must of the spec with its tests.")
    parser.add_argument("--spec", type=Path, default=SPEC_PATH)
    parser.add_argument("--brief", type=Path, default=BRIEF_PATH)
    parser.add_argument("--root", type=Path, default=Path())
    args = parser.parse_args(argv)
    found = trace(args.spec, args.root)
    for must, tests in found.items():
        print(_line(must, tests))
    missing = sum(not tests for tests in found.values())
    print(f"trace: {len(found)} Musts, {missing} with no test")
    unknown = unknown_marks([args.spec, args.brief], args.root)
    for mark, name in unknown:
        print(f"trace: {mark} is not defined in a spec file: {name}")
    if unknown:
        noun = "mark" if len(unknown) == 1 else "marks"
        print(f"trace: {len(unknown)} {noun} with no ID in a spec file")
    print(intent_report(args.spec.read_text(encoding="utf-8")))
    return 1 if missing or unknown or not found else 0


if __name__ == "__main__":
    sys.exit(main())
