from __future__ import annotations

import argparse
import sys
from collections.abc import Iterator
from pathlib import Path

FIXED_AGENTS = ("", "src", "data", "eval", "spec", "docs", "docs/history", "scripts")
OPTIONAL_AGENTS = ("docs/stage-prompts",)
BANNED_PATHS = ("src/refgap", "tests", "prompts", "rules")
PROMPT_HOME = "src/extract/prompts"
SECTIONS = ("## Why", "## How")


def visible(root: Path, pattern: str) -> Iterator[Path]:
    for path in sorted(root.rglob(pattern)):
        if not any(part.startswith(".") for part in path.relative_to(root).parts):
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
    folders += [name for name in OPTIONAL_AGENTS if (root / name).is_dir()]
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


def todo_problems(root: Path) -> list[str]:
    return [
        f"{rel(root, path)}: no AGENTS.md in the same folder"
        for path in visible(root, "TODO.md")
        if not (path.parent / "AGENTS.md").is_file()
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
