from __future__ import annotations

import argparse
import re
import sys
from collections.abc import Callable, Iterator
from pathlib import Path

SUFFIXES = (".ts", ".tsx", ".mts", ".astro", ".css", ".mjs", ".js", ".jsx", ".cjs")
SKIPPED = ("node_modules", "dist", ".astro", "coverage")
REGEX_AFTER = frozenset("(,=:[!&|?{};+-*%<>~^")
FRONTMATTER = re.compile(r"\A---\r?\n(.*?\n)---\r?\n", re.S)
BLOCK = re.compile(r"<(script|style)\b[^>]*>(.*?)</\1>", re.S | re.I)
HTML_COMMENT = re.compile(r"<!--")
KEYWORD_END = re.compile(r"(?<![\w$])(?:return|typeof|case|yield|await|in|of|void|delete|instanceof|new|else|do)\s*\Z")


def skip_literal(text: str, start: int) -> int:
    close = text[start]
    in_class = False
    i = start + 1
    while i < len(text):
        char = text[i]
        if char == "\\":
            i += 2
            continue
        if char == "\n" and close != "`":
            return i
        if close == "/" and char in "[]":
            in_class = char == "["
        elif char == close and not in_class:
            return i + 1
        i += 1
    return len(text)


def comment_end(text: str, start: int) -> int:
    line = text.startswith("//", start)
    end = text.find("\n" if line else "*/", start + 2)
    if end < 0:
        return len(text)
    return end if line else end + 2


def regex_start(text: str, at: int, previous: str) -> bool:
    return not previous or previous in REGEX_AFTER or bool(KEYWORD_END.search(text[max(0, at - 12) : at]))


def expressions(template: str) -> Iterator[tuple[int, str]]:
    depth = start = 0
    for i, char in enumerate(template):
        if char == "{":
            start = i + 1 if depth == 0 else start
            depth += 1
        elif char == "}" and depth:
            depth -= 1
            if depth == 0:
                yield start, template[start:i]


def code_comments(text: str, css: bool = False) -> list[int]:
    found: list[int] = []
    previous = ""
    i = 0
    while i < len(text):
        char = text[i]
        if text.startswith("/*", i) or (not css and text.startswith("//", i)):
            found.append(i)
            i = comment_end(text, i)
        elif char in "'\"`" or (char == "/" and not css and regex_start(text, i, previous)):
            i = skip_literal(text, i)
            previous = char
        else:
            previous = previous if char.isspace() else char
            i += 1
    return found


def astro_comments(text: str) -> list[int]:
    found: list[int] = []
    head = FRONTMATTER.match(text)
    offset = head.end() if head else 0
    if head:
        found.extend(head.start(1) + at for at in code_comments(head.group(1)))
    body = text[offset:]
    for block in BLOCK.finditer(body):
        css = block.group(1).lower() == "style"
        found.extend(offset + block.start(2) + at for at in code_comments(block.group(2), css))
    template = BLOCK.sub(lambda block: " " * len(block.group(0)), body)
    found.extend(offset + hit.start() for hit in HTML_COMMENT.finditer(template))
    found.extend(offset + at + hit for at, code in expressions(template) for hit in code_comments(code))
    return found


SCANNERS: dict[str, Callable[[str], list[int]]] = {
    **dict.fromkeys(SUFFIXES, code_comments),
    ".css": lambda text: code_comments(text, css=True),
    ".astro": astro_comments,
}


def comment_lines(text: str, suffix: str) -> list[int]:
    return sorted({text.count("\n", 0, at) + 1 for at in SCANNERS[suffix](text)})


def web_files(root: Path) -> Iterator[Path]:
    for path in sorted((root / "web").rglob("*")):
        parts = path.relative_to(root).parts
        if path.suffix in SUFFIXES and path.is_file() and not any(part in SKIPPED for part in parts):
            yield path


def scan(root: Path) -> list[str]:
    return [
        f"{path.relative_to(root).as_posix()}:{line}: comment in web code"
        for path in web_files(root)
        for line in comment_lines(path.read_text(encoding="utf-8"), path.suffix)
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Find comments in the web code.")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args(argv)
    problems = scan(args.root.resolve())
    for line in problems:
        print(line)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
