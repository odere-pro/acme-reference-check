"""Frontmatter of Markdown files: check it, stamp it, restore it.

Usage:
  md_frontmatter.py check [--root DIR]
  md_frontmatter.py stamp FILE --description TEXT --tags a,b [--timestamp T]
  md_frontmatter.py restore FILE

Each Markdown file starts with a block of 3 keys: description, tags and timestamp.
check prints one line for each problem: `path: rule: message`.
stamp adds a block to a file that has none. Without --timestamp it uses the first commit of the
file in UTC, or the system clock when git does not know the file.
restore puts the block of the committed file back on a file that a generator rewrote.

Exit codes: 0 = good, 1 = check found a problem, 2 = a file cannot be changed.
"""

from __future__ import annotations

import argparse
import re
import sys
from datetime import UTC, datetime
from pathlib import Path

from devkit_lints import lint_style, resolve_root
from devkit_lints.changed_files import BaseError
from devkit_lints.changed_files import git as run_git

EXEMPT = frozenset({".github/pull_request_template.md", "docs/ai-inventory.md"})
KEYS = ("description", "tags", "timestamp")
MAX_DESCRIPTION = 200
MAX_TAGS = 5
TAGS = frozenset(
    [
        "agents",
        "todo",
        "readme",
        "changelog",
        "contributing",
        "spec",
        "requirements",
        "decisions",
        "regulations",
        "models",
        "design",
        "architecture",
        "adr",
        "test-plan",
        "guardrails",
        "runbook",
        "presentation",
        "demo",
        "history",
        "record",
        "plan",
        "hours",
        "work-log",
        "stage-prompt",
        "prompt",
        "eval",
        "results",
        "evidence",
        "generated",
        "github",
        "ci",
        "security",
        "root",
        "src",
        "pipeline",
        "cli",
        "api",
        "bundle",
        "privacy",
        "config",
        "gateway",
        "rules",
        "extract",
        "validate",
        "merge",
        "audit",
        "data",
        "docs",
        "scripts",
    ]
)
DESCRIPTION = re.compile(r'^description: "([^"\\]*)"$')
TAG_LINE = re.compile(r"^tags: \[([^\]]*)\]$")
TIMESTAMP_LINE = re.compile(r"^timestamp: (\S+)$")
TIME_FORMAT = "%Y-%m-%dT%H:%M:%SZ"
FENCE = "---"


def split_block(text: str) -> tuple[list[str], str] | None:
    lines = text.split("\n")
    if lines[0] != FENCE or FENCE not in lines[1:]:
        return None
    end = lines.index(FENCE, 1)
    return lines[1:end], "\n".join(lines[end + 1 :])


def block_problems(head: list[str], rest: str, level: int, glossary: tuple[str, ...]) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    if [line.split(":", 1)[0] for line in head] != list(KEYS):
        return [("frontmatter", "the keys are not exactly description, tags, timestamp in this order")]
    if not rest.startswith("\n") or rest.startswith("\n\n") or rest == "\n":
        out.append(("frontmatter", "one blank line, then content, must follow the closing fence"))
    out.extend(description_problems(head[0], level, glossary))
    out.extend(tag_problems(head[1]))
    out.extend(timestamp_problems(head[2]))
    return out


def description_problems(line: str, level: int, glossary: tuple[str, ...]) -> list[tuple[str, str]]:
    found = DESCRIPTION.match(line)
    if not found:
        return [("description", 'must be one line: description: "text" with no inner quote or backslash')]
    text = found.group(1)
    out: list[tuple[str, str]] = []
    if not 1 <= len(text) <= MAX_DESCRIPTION:
        out.append(("description", f"has {len(text)} characters, must have 1 to {MAX_DESCRIPTION}"))
    if not text.endswith("."):
        out.append(("description", "must end with a period"))
    for problem in lint_style.check_text(text, "description", level, (), glossary):
        out.append(("description", f"{problem.rule} {problem.detail}"))
    return out


def tag_problems(line: str) -> list[tuple[str, str]]:
    found = TAG_LINE.match(line)
    if not found:
        return [("tags", "must be one line: tags: [a, b]")]
    tags = found.group(1).split(", ") if found.group(1) else []
    out: list[tuple[str, str]] = []
    if not 1 <= len(tags) <= MAX_TAGS:
        out.append(("tags", f"has {len(tags)} tags, must have 1 to {MAX_TAGS}"))
    if len(set(tags)) != len(tags):
        out.append(("tags", "has a duplicate tag"))
    out.extend(("tags", f"'{tag}' is not in the tag list") for tag in tags if tag not in TAGS)
    return out


def timestamp_problems(line: str) -> list[tuple[str, str]]:
    found = TIMESTAMP_LINE.match(line)
    if not found:
        return [("timestamp", "must be one line: timestamp: YYYY-MM-DDTHH:MM:SSZ")]
    try:
        datetime.strptime(found.group(1), TIME_FORMAT)
    except ValueError:
        return [("timestamp", f"'{found.group(1)}' is not a real UTC time in the form YYYY-MM-DDTHH:MM:SSZ")]
    return []


def file_problems(text: str, rel: str, level: int, glossary: tuple[str, ...]) -> list[str]:
    if rel in EXEMPT:
        return []
    parts = split_block(text)
    if parts is None:
        return [f"{rel}: frontmatter: line 1 must be ---"]
    head, rest = parts
    return [f"{rel}: {rule}: {message}" for rule, message in block_problems(head, rest, level, glossary)]


def check(root: Path) -> list[str]:
    level, _ = lint_style.ste_settings(root)
    glossary = lint_style.ste_glossary(root)
    problems: list[str] = []
    for path in lint_style.md_files(root):
        rel = path.relative_to(root).as_posix()
        problems.extend(file_problems(path.read_text(encoding="utf-8"), rel, level, glossary))
    return problems


def git(root: Path, *args: str) -> str:
    try:
        return str(run_git(root, *args)).strip()
    except BaseError:
        return ""


def first_commit_time(path: Path) -> str:
    stamps = git(resolve_root(None), "log", "--follow", "--format=%cI", "--", str(path.resolve())).splitlines()
    if stamps:
        return datetime.fromisoformat(stamps[-1]).astimezone(UTC).strftime(TIME_FORMAT)
    return datetime.now(UTC).strftime(TIME_FORMAT)


def stamp(path: Path, description: str, tags: str, timestamp: str | None) -> list[str]:
    text = path.read_text(encoding="utf-8")
    if split_block(text) is not None:
        return [f"{path}: frontmatter: the file has a block already"]
    root = resolve_root(None)
    when = timestamp or first_commit_time(path)
    names = ", ".join(tags.split(","))
    block = f'{FENCE}\ndescription: "{description}"\ntags: [{names}]\ntimestamp: {when}\n{FENCE}\n\n'
    level, _ = lint_style.ste_settings(root)
    problems = file_problems(block + text, path.as_posix(), level, lint_style.ste_glossary(root))
    if problems:
        return problems
    path.write_text(block + text, encoding="utf-8")
    return []


def restore(path: Path) -> list[str]:
    root = resolve_root(None)
    text = path.read_text(encoding="utf-8")
    if split_block(text) is not None:
        return []
    old = git(root, "show", f"HEAD:{path.resolve().relative_to(root).as_posix()}")
    parts = split_block(old)
    if parts is None:
        return [f"{path}: frontmatter: the committed file has no block"]
    head = "\n".join(parts[0])
    path.write_text(f"{FENCE}\n{head}\n{FENCE}\n\n{text}", encoding="utf-8")
    return []


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    one = sub.add_parser("check")
    one.add_argument("--root", type=Path, default=None)
    two = sub.add_parser("stamp")
    two.add_argument("file", type=Path)
    two.add_argument("--description", required=True)
    two.add_argument("--tags", required=True)
    two.add_argument("--timestamp", default=None)
    three = sub.add_parser("restore")
    three.add_argument("file", type=Path)
    args = ap.parse_args(argv)
    try:
        if args.command == "check":
            problems = check(resolve_root(args.root))
        elif args.command == "stamp":
            problems = stamp(args.file, args.description, args.tags, args.timestamp)
        else:
            problems = restore(args.file)
    except (OSError, ValueError) as err:
        print(f"md_frontmatter: {err}", file=sys.stderr)
        return 2
    for line in problems:
        print(line)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
