from __future__ import annotations

import math
import re
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
PAGES = "web/src/content/parts"
FRONTMATTER = re.compile(r"\A---\n.*?\n---\n", re.DOTALL)
COMMENT = re.compile(r"<!--.*?-->\n?", re.DOTALL)
SOURCE_WIDGET = re.compile(r"\{\{[^}]*\}\}|```.*?```", re.DOTALL)
PARTS = [
    ("index", "Idea"),
    ("try", "Run and test"),
    ("architecture", "Architecture"),
    ("built", "How I built it"),
    ("practices", "Practices"),
    ("docs", "Docs"),
    ("faq", "FAQ"),
    ("data", "Data set explorer"),
    ("next", "Next steps"),
]
WORDS_PER_MIN = 200
TALK_MINUTES = {"index": 3, "try": 10, "architecture": 7, "built": 4, "practices": 6}
BRANCH = "main"


def read(path: str) -> str:
    return COMMENT.sub("", FRONTMATTER.sub("", (ROOT / path).read_text(encoding="utf-8")))


def part_of(text: str, heading: str, level: str = "##") -> str:
    start = text.index(f"{level} {heading}")
    end = text.find(f"\n{level} ", start + 1)
    return text[start : end if end > 0 else len(text)]


def after_heading(text: str) -> str:
    return text.split("\n", 1)[1]


def repo_url() -> str:
    found = re.search(r"^\| GitHub \| (https://\S+) \|$", read("docs/author.md"), re.M)
    if found is None:
        raise ValueError("docs/author.md: no GitHub row")
    return found.group(1)


def author_rows() -> list[tuple[str, str]]:
    return re.findall(r"^\| (\w+) \| (https://\S+) \|$", read("docs/author.md"), re.M)


def prose(source: str) -> str:
    text = SOURCE_WIDGET.sub(" ", source)
    return "\n".join(line for line in text.splitlines() if not line.lstrip().startswith("|"))


def read_minutes(source: str) -> int:
    words = len(re.findall(r"\w+", SOURCE_WIDGET.sub(" ", source)))
    return max(1, math.ceil(words / WORDS_PER_MIN))
