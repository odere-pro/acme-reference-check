from __future__ import annotations

import argparse
import html
import os
import re
import sys
from pathlib import Path

from markdown_it import MarkdownIt
from site_data import all_csv

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
FRONTMATTER = re.compile(r"\A---\n.*?\n---\n", re.DOTALL)
COMMENT = re.compile(r"<!--.*?-->\n?", re.DOTALL)
MERMAID = re.compile(r'<pre><code class="language-mermaid">(.*?)</code></pre>', re.DOTALL)
SLIDE = re.compile(r"^## Slide (\d+): (.+)$", re.M)
PART_ROW = re.compile(r"^\| (\d) (.+?) \| (\d+)(?: to (\d+)| and (\d+))? \| (\d+) \|$", re.M)
TABS = [
    ("index.html", "Get started"),
    ("presentation.html", "Presentation"),
    ("guide.html", "Guide"),
    ("design.html", "System design"),
    ("worklog.html", "Work log"),
    ("evals.html", "Evals and models"),
]
MD = MarkdownIt("commonmark", {"html": False}).enable("table")


def repo_url() -> str:
    server, repo = os.environ.get("GITHUB_SERVER_URL", ""), os.environ.get("GITHUB_REPOSITORY", "")
    return f"{server}/{repo}" if server and repo else ""


def read(path: str) -> str:
    return COMMENT.sub("", FRONTMATTER.sub("", (ROOT / path).read_text(encoding="utf-8")))


def md(text: str) -> str:
    return MERMAID.sub(r'<pre class="mermaid">\1</pre>', MD.render(text))


def part_of(text: str, heading: str, level: str = "##") -> str:
    start = text.index(f"{level} {heading}")
    end = text.find(f"\n{level} ", start + 1)
    return text[start : end if end > 0 else len(text)]


def data_block(name: str, csv_text: str, chart: str = "") -> str:
    extra = f' data-chart="{chart}"' if chart else ""
    return (
        f'<div class="csv" data-csv="{name}"{extra}></div>\n'
        f'<pre hidden class="csv" id="csv-{name}">{html.escape(csv_text)}</pre>\n'
        f'<p class="source">Data: <a href="data/{name}.csv">data/{name}.csv</a></p>'
    )


def page(file: str, title: str, body: str) -> str:
    nav = "".join(f'<a href="{f}"{" aria-current=page" if f == file else ""}>{label}</a>' for f, label in TABS)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} | Referral check</title><link rel="stylesheet" href="style.css"></head>
<body><header><p class="label">Prototype. Synthetic data only.</p><nav>{nav}</nav></header>
<main>{body}</main><script src="site.js"></script></body></html>
"""


def get_started(csvs: dict[str, str]) -> str:
    readme = read("README.md")
    hours = next(x for x in read("docs/history/hours.md").splitlines() if x.startswith("Reported total"))
    parts = [part_of(readme, h) for h in ("What the tool does", "Data", "Quick start", "Run the check")]
    intro = "# Referral check\n\n" + readme.split("\n\n")[1] + "\n"
    url = repo_url()
    repo = f"- Repository: [{url}]({url})\n" if url else "- Repository: the link of this site on GitHub\n"
    links = f"\n## Links\n\n{repo}- Hours: {hours}\n"
    return md(intro + "\n".join(parts) + links)


def parts_table() -> list[tuple[int, str, int, int, int]]:
    out = []
    for found in PART_ROW.finditer(read("docs/presentation/slides.md")):
        number, name, first, last, other, minutes = found.groups()
        out.append((int(number), name, int(first), int(last or other or first), int(minutes)))
    return out


def presentation() -> str:
    text = read("docs/presentation/slides.md")
    matches = list(SLIDE.finditer(text))
    parts = parts_table()
    slides = []
    for index, found in enumerate(matches):
        number = int(found.group(1))
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        part = next(p for p in parts if p[2] <= number <= p[3])
        head = f"Part {part[0]}: {part[1]} ({part[4]} min). Slide {number} of {len(matches)}"
        body = md(text[found.start() : end].replace(f"## Slide {number}: ", "## ", 1))
        slides.append(f'<section class="slide" data-part="{head}">{body}</section>')
    controls = (
        '<div class="controls"><button id="prev" type="button">Prev</button>'
        '<span id="counter" aria-live="polite"></span><button id="next" type="button">Next</button></div>'
    )
    demo = demo_panels()
    return controls + "\n".join(slides) + demo


def demo_panels() -> str:
    folder = ROOT / "site" / "demo"
    files = sorted(folder.glob("step-*.txt")) if folder.is_dir() else []
    if not files:
        return ""
    panels = "".join(
        f'<h3>{f.stem}</h3><pre class="terminal">{html.escape(f.read_text(encoding="utf-8"))}</pre>' for f in files
    )
    return f'<section class="demo"><h2>Demo backup</h2><p>The saved output of each demo step.</p>{panels}</section>'


def design() -> str:
    arch = read("docs/architecture.md")
    adr = read("docs/adr/0001-rules-decide-model-extracts.md")
    return md(arch) + '<section class="adr">' + md(adr) + "</section>"


def worklog(csvs: dict[str, str]) -> str:
    log = read("docs/history/ai-work-log.md")
    log = log[: log.index("\n## Hours")] if "\n## Hours" in log else log
    tools = read("docs/history/tools.md")
    time = "## Time per stage\n\nThe bars show the measured minutes of each stage. The table holds each value."
    return md(time) + data_block("time", csvs["time"], chart="measured_min") + md(tools) + md(log)


def evals(csvs: dict[str, str]) -> str:
    evidence = read("eval/evidence.md")
    head = "# Evals and models\n\nEach number comes from `eval/RESULTS.md`, `eval/cases.yaml` and `models.yaml`."
    blocks = [
        md(head + "\n\n## Results"),
        data_block("evals", csvs["evals"]),
        md("## Cases"),
        data_block("cases", csvs["cases"]),
        md("## Models"),
        data_block("models", csvs["models"]),
        md(evidence),
    ]
    return "\n".join(blocks)


def build(out: Path) -> list[Path]:
    csvs = all_csv(ROOT)
    (out / "data").mkdir(parents=True, exist_ok=True)
    written = []
    for name, text in csvs.items():
        path = out / "data" / f"{name}.csv"
        path.write_text(text, encoding="utf-8")
        written.append(path)
    bodies = {
        "index.html": get_started(csvs),
        "presentation.html": presentation(),
        "guide.html": md(read("docs/usage.md")),
        "design.html": design(),
        "worklog.html": worklog(csvs),
        "evals.html": evals(csvs),
    }
    for file, title in TABS:
        path = out / file
        path.write_text(page(file, title, bodies[file]), encoding="utf-8")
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
