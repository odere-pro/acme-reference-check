from __future__ import annotations

import argparse
import html
import json
import math
import os
import re
import shutil
import sys
from collections.abc import Callable
from pathlib import Path

from markdown_it import MarkdownIt
from site_code import colour_shell
from site_data import all_csv
from site_frame import Page, site_page

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
PAGES, DIAGRAMS = "web/src/content/parts", ROOT / "docs" / "diagrams"
FRONTMATTER = re.compile(r"\A---\n.*?\n---\n", re.DOTALL)
COMMENT = re.compile(r"<!--.*?-->\n?", re.DOTALL)
TITLE = re.compile(r"\A\s*# (.+?)\n+(.+?)\n\n", re.DOTALL)
WIDGET = re.compile(r"<p>\{\{([\w-]+)(?:: ([^}]+))?\}\}</p>")
WIDGET_LINE = re.compile(r"^([ \t]*\{\{[^}]*\}\}[ \t]*)$", re.M)
SOURCE_WIDGET = re.compile(r"\{\{[^}]*\}\}|```.*?```", re.DOTALL)
LINK = re.compile(r'<a href="([^"]*)">(.*?)</a>', re.DOTALL)
KEEP_LINK = re.compile(r"^(https?://|#|data/|[\w-]+\.(html|json|csv|svg)$)")
BADGE = re.compile(r"<td>(PASS|FAIL|REPORT|SKIP|REVIEW)</td>")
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
OLD_PAGES = ("try.html", "architecture.html", "built.html", "practices.html", "docs.html", "faq.html")
WORDS_PER_MIN = 200
TALK_MINUTES = {"index": 3, "try": 10, "architecture": 7, "built": 4, "practices": 6}
BRANCH = "main"
CODE = re.compile(r"(?<!\">)<code>([\w./@-]*[./][\w./@-]*)</code>(?!</a>)")
BOTTOM_LINE = "<strong>Bottom line:</strong> "
MD = MarkdownIt("commonmark", {"html": False}).enable("table")
Widgets = dict[str, Callable[[str], str]]


def read(path: str) -> str:
    return COMMENT.sub("", FRONTMATTER.sub("", (ROOT / path).read_text(encoding="utf-8")))


def body_of(text: str) -> str:
    return re.sub(r"\A\s*# .+\n", "", text, count=1)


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


def repo_path(text: str, base: str) -> str | None:
    for candidate in (text, os.path.join(base, text)):
        path = os.path.normpath(candidate.split("#")[0])
        if path and path != "." and not path.startswith("..") and (ROOT / path).exists():
            return path
    return None


def file_url(path: str) -> str:
    kind = "tree" if (ROOT / path).is_dir() else "blob"
    return f"{repo_url()}/{kind}/{BRANCH}/{path}"


def link(href: str, label: str, base: str) -> str:
    if KEEP_LINK.match(href):
        external = ' target="_blank" rel="noopener"' if href.startswith("http") else ""
        return f'<a href="{href}"{external}>{label}</a>'
    path = repo_path(href, base)
    if path is None:
        raise ValueError("the link names no file of the repo", base, href)
    return f'<a href="{file_url(path)}" target="_blank" rel="noopener">{label}</a>'


def code_link(match: re.Match[str], base: str) -> str:
    path = repo_path(html.unescape(match.group(1)), base)
    if path is None:
        return match.group(0)
    return f'<a href="{file_url(path)}" target="_blank" rel="noopener">{match.group(0)}</a>'


def md(text: str, base: str = PAGES) -> str:
    out = CODE.sub(lambda m: code_link(m, base), colour_shell(MD.render(text)))
    out = LINK.sub(lambda m: link(m.group(1), m.group(2), base), out).replace(BOTTOM_LINE, "")
    return BADGE.sub(r'<td><span class="badge \1">\1</span></td>', out)


def csv_link(name: str) -> str:
    return f'<p class="source"><a href="data/{name}.csv" download>Download CSV</a></p>'


def csv_block(name: str, csv_text: str, chart: str = "") -> str:
    extra = f' data-chart="{chart}"' if chart else ""
    return (
        f'<div class="csv" data-csv="{name}"{extra}></div>\n'
        f'<pre hidden class="csv" id="csv-{name}">{html.escape(csv_text)}</pre>\n{csv_link(name)}'
    )


def author_rows() -> list[tuple[str, str]]:
    return re.findall(r"^\| (\w+) \| (https://\S+) \|$", read("docs/author.md"), re.M)


def author_links() -> str:
    return "".join(f'<a href="{html.escape(u)}" target="_blank" rel="noopener">{n}</a>' for n, u in author_rows())


def prose(source: str) -> str:
    text = SOURCE_WIDGET.sub(" ", source)
    return "\n".join(line for line in text.splitlines() if not line.lstrip().startswith("|"))


def read_minutes(source: str) -> int:
    words = len(re.findall(r"\w+", SOURCE_WIDGET.sub(" ", source)))
    return max(1, math.ceil(words / WORDS_PER_MIN))


def render(name: str, label: str, widgets: Widgets) -> Page:
    source = read(f"{PAGES}/{name}.md")
    found = TITLE.match(source)
    if found is None:
        raise ValueError("the page has no title and lead", name)
    title, lead = found.group(1), " ".join(found.group(2).split())
    body = md(WIDGET_LINE.sub(r"\n\1\n", source[found.end() :]))

    def expand(match: re.Match[str]) -> str:
        return widgets[match.group(1)]((match.group(2) or "").strip())

    return Page(name, label, title, lead, WIDGET.sub(expand, body), TALK_MINUTES.get(name, read_minutes(source)))


def build(out: Path) -> list[Path]:
    from site_widgets import openapi_schema, strip_examples, widgets

    csvs = all_csv(ROOT)
    (out / "data").mkdir(parents=True, exist_ok=True)
    written = []
    for name, text in csvs.items():
        path = out / "data" / f"{name}.csv"
        path.write_text(text, encoding="utf-8")
        written.append(path)
    schema = openapi_schema()
    spec = out / "openapi.json"
    spec.write_text(json.dumps(strip_examples(schema), indent=2) + "\n", encoding="utf-8")
    written.append(spec)
    for svg in sorted(DIAGRAMS.glob("*.svg")):
        written.append(Path(shutil.copyfile(svg, out / svg.name)))
    found = widgets(csvs, schema)
    page = out / "index.html"
    page.write_text(site_page([render(n, label, found) for n, label in PARTS], author_links()), encoding="utf-8")
    for old in OLD_PAGES:
        (out / old).unlink(missing_ok=True)
    return [*written, page]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build the presentation site from the repo files.")
    parser.add_argument("--out", type=Path, default=ROOT / "site")
    args = parser.parse_args(argv)
    written = build(args.out)
    print(f"build_site: {len(written)} files in {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
