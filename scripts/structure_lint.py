from __future__ import annotations

import argparse
import re
import sys
from collections.abc import Iterator
from pathlib import Path

FIXED_AGENTS = ("", "src", "data", "eval", "spec", "docs", "scripts", "ops", "web")
SKIPPED = ("node_modules",)
BANNED_PATHS = ("src/refgap", "tests", "prompts", "rules")
PROMPT_HOME = "src/extract/prompts"
SECTIONS = ("## Why", "## How")
TODO_BOTTOM = re.compile(r"^\*\*Bottom line:\*\* (\d+) open (items?)\. Remove an item when it is done\.$")
TODO_HEADER = "| Item | Why it is open | Who decides |"
TODO_RULE = "|---|---|---|"
STYLE_OFF = "<!-- lint-style: off"


def visible(root: Path, pattern: str) -> Iterator[Path]:
    for path in sorted(root.rglob(pattern)):
        parts = path.relative_to(root).parts
        if not any(part.startswith(".") or part in SKIPPED for part in parts):
            yield path


def rel(root: Path, path: Path) -> str:
    return path.relative_to(root).as_posix() or "."


def feature_folders(root: Path) -> list[str]:
    src = root / "src"
    if not src.is_dir():
        return []
    return [
        f"src/{child.name}"
        for child in sorted(src.iterdir())
        if child.is_dir() and not child.name.startswith(".") and (child / "__init__.py").is_file()
    ]


def agents_problems(root: Path) -> list[str]:
    folders = list(FIXED_AGENTS) + feature_folders(root)
    out: list[str] = []
    for folder in folders:
        path = root / folder / "AGENTS.md"
        label = f"{folder}/AGENTS.md" if folder else "AGENTS.md"
        if not path.is_file():
            out.append(f"{label}: missing")
            continue
        lines = path.read_text(encoding="utf-8").splitlines()
        if not any(line.startswith("**Bottom line:**") for line in lines):
            out.append(f"{label}: no line that starts with **Bottom line:**")
        out.extend(f"{label}: no heading {heading}" for heading in SECTIONS if heading not in lines)
    return out


def tests_problems(root: Path) -> list[str]:
    out: list[str] = []
    for folder in feature_folders(root):
        tests = root / folder / "tests"
        if not any(tests.glob("test_*.py")):
            out.append(f"{folder}/tests: no test_*.py file")
    for tests in visible(root, "tests"):
        if not tests.is_dir():
            continue
        for path in visible(tests, "*.py"):
            if not path.name.startswith("test_"):
                out.append(f"{rel(root, path)}: only test_*.py files are allowed in a tests folder")
    return out


def _todo_rows(lines: list[str]) -> int | None:
    for index, line in enumerate(lines[:-1]):
        if line == TODO_HEADER and lines[index + 1] == TODO_RULE:
            rest = lines[index + 2 :]
            return next((n for n, row in enumerate(rest) if not row.startswith("|")), len(rest))
    return None


def _todo_count(lines: list[str]) -> int | None:
    for line in lines:
        found = TODO_BOTTOM.match(line)
        if found and (found.group(2) == "item") == (found.group(1) == "1"):
            return int(found.group(1))
    return None


def _todo_format(label: str, path: Path) -> list[str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    count, rows = _todo_count(lines), _todo_rows(lines)
    if count is None:
        return [f"{label}: no line **Bottom line:** N open items. Remove an item when it is done."]
    if rows is None:
        return [f"{label}: no table header {TODO_HEADER}"]
    if count != rows:
        noun = "row" if rows == 1 else "rows"
        return [f"{label}: the Bottom line gives {count} open items, and the table has {rows} {noun}"]
    return []


def todo_problems(root: Path) -> list[str]:
    out: list[str] = []
    for path in visible(root, "TODO.md"):
        label = rel(root, path)
        if not (path.parent / "AGENTS.md").is_file():
            out.append(f"{label}: no AGENTS.md in the same folder")
        out.extend(_todo_format(label, path))
    return out


def style_off_problems(root: Path) -> list[str]:
    return [
        f"{rel(root, path)}: a lint-style opt-out line (hard rule 14)"
        for path in visible(root, "*.md")
        if STYLE_OFF in path.read_text(encoding="utf-8")
    ]


def prompt_problems(root: Path) -> list[str]:
    out: list[str] = []
    for folder in visible(root, "prompts"):
        if not folder.is_dir():
            continue
        if rel(root, folder) != PROMPT_HOME:
            out.append(f"{rel(root, folder)}: a folder named prompts is allowed only at {PROMPT_HOME}")
            continue
        out.extend(
            f"{rel(root, path)}: the name has no @v"
            for path in sorted(folder.rglob("*"))
            if path.is_file() and "@v" not in path.name
        )
    return out


def old_path_problems(root: Path) -> list[str]:
    return [f"{name}: this folder must not exist" for name in BANNED_PATHS if (root / name).exists()]


def lint(root: Path) -> list[str]:
    return [
        *agents_problems(root),
        *tests_problems(root),
        *todo_problems(root),
        *style_off_problems(root),
        *prompt_problems(root),
        *old_path_problems(root),
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check the folder structure of the repo.")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args(argv)
    problems = lint(args.root.resolve())
    for line in problems:
        print(line)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
