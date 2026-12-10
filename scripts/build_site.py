from __future__ import annotations

import argparse
import html
import json
import math
import os
import re
import shutil
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

from markdown_it import MarkdownIt
from site_data import all_csv

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
PAGES, DIAGRAMS = "site/pages", ROOT / "docs" / "diagrams"
FRONTMATTER = re.compile(r"\A---\n.*?\n---\n", re.DOTALL)
COMMENT = re.compile(r"<!--.*?-->\n?", re.DOTALL)
TITLE = re.compile(r"\A\s*# (.+?)\n+(.+?)\n\n", re.DOTALL)
WIDGET = re.compile(r"<p>\{\{([\w-]+)(?:: ([^}]+))?\}\}</p>")
WIDGET_LINE = re.compile(r"^([ \t]*\{\{[^}]*\}\}[ \t]*)$", re.M)
SOURCE_WIDGET = re.compile(r"\{\{[^}]*\}\}|```.*?```", re.DOTALL)
H2 = re.compile(r"<h2>(.*?)</h2>", re.DOTALL)
TAG = re.compile(r"<[^>]+>")
LINK = re.compile(r'<a href="([^"]*)">(.*?)</a>', re.DOTALL)
KEEP_LINK = re.compile(r"^(https?://|#|data/|[\w-]+\.(html|json|csv|svg)$)")
BADGE = re.compile(r"<td>(PASS|FAIL|REPORT|SKIP|REVIEW)</td>")
TABS = [
    ("index.html", "Idea"),
    ("try.html", "Run and test"),
    ("architecture.html", "Architecture"),
    ("built.html", "How I built it"),
    ("practices.html", "Practices"),
]
WORDS_PER_MIN = 200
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
        raise ValueError(f"{base}: the link {href} names no file of the repo")
    return f'<a href="{file_url(path)}" target="_blank" rel="noopener">{label}</a>'


def code_link(match: re.Match[str], base: str) -> str:
    path = repo_path(html.unescape(match.group(1)), base)
    if path is None:
        return match.group(0)
    return f'<a href="{file_url(path)}" target="_blank" rel="noopener">{match.group(0)}</a>'


def md(text: str, base: str = PAGES) -> str:
    out = CODE.sub(lambda m: code_link(m, base), MD.render(text))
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


def author_links() -> str:
    rows = re.findall(r"^\| (\w+) \| (https://\S+) \|$", read("docs/author.md"), re.M)
    return "".join(f'<a href="{html.escape(u)}" target="_blank" rel="noopener">{n}</a>' for n, u in rows)


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", TAG.sub("", text).lower()).strip("-")


def with_toc(body: str) -> tuple[str, str]:
    heads = [m.group(1) for m in H2.finditer(body)]
    body = H2.sub(lambda m: f'<h2 id="{slug(m.group(1))}">{m.group(1)}</h2>', body)
    items = "".join(f'<li><a href="#{slug(h)}">{TAG.sub("", h)}</a></li>' for h in heads)
    return body, f'<nav class="toc" aria-label="On this page"><p>On this page</p><ol>{items}</ol></nav>'


def prose(source: str) -> str:
    text = SOURCE_WIDGET.sub(" ", source)
    return "\n".join(line for line in text.splitlines() if not line.lstrip().startswith("|"))


def read_minutes(source: str) -> int:
    words = len(re.findall(r"\w+", SOURCE_WIDGET.sub(" ", source)))
    return max(1, math.ceil(words / WORDS_PER_MIN))


def build_info() -> str:
    found = subprocess.run(["git", "log", "-1", "--format=%h %cs"], cwd=ROOT, capture_output=True, text=True)
    return found.stdout.strip() or "unknown commit"


def page(file: str, title: str, lead: str, body: str, minutes: int) -> str:
    number = next(i for i, (f, _) in enumerate(TABS, 1) if f == file)
    nav = "".join(f'<a href="{f}"{" aria-current=page" if f == file else ""}>{label}</a>' for f, label in TABS)
    links = author_links()
    content, toc = with_toc(body)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} | Referral gap check</title><link rel="stylesheet" href="style.css"></head>
<body><header><div class="top"><a class="brand" href="index.html">Referral gap check</a>
<span class="label">Prototype. Synthetic data only.</span><span class="author">{links}</span></div>
<nav class="tabs">{nav}</nav></header>
<main><p class="kicker">Part {number} of {len(TABS)} · about {minutes} min read</p>
<h1>{html.escape(title)}</h1><p class="lead">{html.escape(lead)}</p>{toc}{content}</main>
<footer><span class="author">{links}</span><span>Built by <code>make site</code> from {build_info()}.</span></footer>
<script src="site.js"></script></body></html>
"""


def render(file: str, widgets: Widgets) -> str:
    source = read(f"{PAGES}/{file.replace('.html', '.md')}")
    found = TITLE.match(source)
    if found is None:
        raise ValueError(f"{file}: the page has no title and lead")
    title, lead = found.group(1), " ".join(found.group(2).split())
    body = md(WIDGET_LINE.sub(r"\n\1\n", source[found.end() :]))

    def expand(match: re.Match[str]) -> str:
        return widgets[match.group(1)]((match.group(2) or "").strip())

    return page(file, title, lead, WIDGET.sub(expand, body), read_minutes(source))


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
    for file, _ in TABS:
        path = out / file
        path.write_text(render(file, found), encoding="utf-8")
        written.append(path)
    return written


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build the presentation site from the repo files.")
    parser.add_argument("--out", type=Path, default=ROOT / "site")
    args = parser.parse_args(argv)
    written = build(args.out)
    print(f"build_site: {len(written)} files in {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
