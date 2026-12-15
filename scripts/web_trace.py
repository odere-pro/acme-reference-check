from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SPEC = "spec/02-compiled-spec.md"
SKIPPED = ("node_modules", "dist", ".astro", "coverage")
SPEC_ROW = re.compile(r"^\| (R-[A-Z]+\d+) \|", re.M)
CALL = re.compile(r"(?<![\w.$])(?:it|test)(?:\.\w+(?:\([^()]*\))?)*\(\s*")
TITLE = re.compile(r"""(["'`])((?:\\.|(?!\1).)*)\1""", re.S)
ID = re.compile(r"(R-[A-Z]+\d+)\b(.*)", re.S)


def spec_ids(text: str) -> set[str]:
    return set(SPEC_ROW.findall(text))


def title_problem(title: str, known: set[str]) -> str | None:
    found = ID.match(title)
    if not found:
        return "the test title does not start with an R- ID"
    if found.group(1) not in known:
        return f"{found.group(1)} is not in {SPEC}"
    if not found.group(2).strip():
        return "the test title has no text after the R- ID"
    return None


def title_problems(text: str, known: set[str]) -> list[str]:
    out: list[str] = []
    for call in CALL.finditer(text):
        line = text.count("\n", 0, call.start()) + 1
        title = TITLE.match(text, call.end())
        problem = title_problem(title.group(2), known) if title else "the test title is not a string literal"
        if problem:
            out.append(f"{line}: {problem}")
    return out


def scan(root: Path, known: set[str]) -> list[str]:
    return [
        f"{path.relative_to(root).as_posix()}:{problem}"
        for path in sorted((root / "web").rglob("*.test.ts"))
        if not any(part in SKIPPED for part in path.relative_to(root).parts)
        for problem in title_problems(path.read_text(encoding="utf-8"), known)
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check that each web test title starts with a requirement ID.")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args(argv)
    root = args.root.resolve()
    try:
        known = spec_ids((root / SPEC).read_text(encoding="utf-8"))
    except OSError:
        print(f"{SPEC}: cannot read")
        return 2
    problems = scan(root, known)
    print("\n".join(problems), end="\n" if problems else "")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
