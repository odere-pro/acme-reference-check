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
from site_frame import Page, site_pages

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
PAGES, DIAGRAMS = "site/pages", ROOT / "docs" / "diagrams"
FRONTMATTER = re.compile(r"\A---\n.*?\n---\n", re.DOTALL)
COMMENT = re.compile(r"<!--.*?-->\n?", re.DOTALL)
TITLE = re.compile(r"\A\s*# (.+?)\n+(.+?)\n\n", re.DOTALL)
WIDGET = re.compile(r"<p>\{\{([\w-]+)(?:: ([^}]+))?\}\}</p>")
WIDGET_LINE = re.compile(r"^([ \t]*\{\{[^}]*\}\}[ \t]*)$", re.M)
SOURCE_WIDGET = re.compile(r"\{\{[^}]*\}\}|```.*?```", re.DOTALL)
LINK = re.compile(r'<a href="([^"]*)">(.*?)</a>', re.DOTALL)
KEEP_LINK = re.compile(r"^(https?://|#|data/|[\w-]+\.(html|json|csv|svg)$)")
HEADING = re.compile(r"<(/?)h([2-5])(?=[ >])")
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


def prose(source: str) -> str:
    text = SOURCE_WIDGET.sub(" ", source)
    return "\n".join(line for line in text.splitlines() if not line.lstrip().startswith("|"))


def read_minutes(source: str) -> int:
    words = len(re.findall(r"\w+", SOURCE_WIDGET.sub(" ", source)))
    return max(1, math.ceil(words / WORDS_PER_MIN))


def build_info() -> str:
    found = subprocess.run(["git", "log", "-1", "--format=%h %cs"], cwd=ROOT, capture_output=True, text=True)
    return found.stdout.strip() or "unknown commit"


def demote(fragment: str) -> str:
    if "<h2" not in fragment:
        return fragment
    return HEADING.sub(lambda m: f"<{m[1]}h{min(int(m[2]) + 1, 6)}", fragment)


def render(file: str, label: str, widgets: Widgets) -> Page:
    source = read(f"{PAGES}/{file.replace('.html', '.md')}")
    found = TITLE.match(source)
    if found is None:
        raise ValueError(f"{file}: the page has no title and lead")
    title, lead = found.group(1), " ".join(found.group(2).split())
    body = md(WIDGET_LINE.sub(r"\n\1\n", source[found.end() :]))

    def expand(match: re.Match[str]) -> str:
        return demote(widgets[match.group(1)]((match.group(2) or "").strip()))

    return Page(file, label, title, lead, WIDGET.sub(expand, body), read_minutes(source))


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
    built = site_pages([render(file, label, found) for file, label in TABS], author_links(), build_info())
    for file, text in built.items():
        path = out / file
        path.write_text(text, encoding="utf-8")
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
