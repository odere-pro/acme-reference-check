from __future__ import annotations

import argparse
import html
import json
import re
import sys
import tempfile
from pathlib import Path
from typing import Any

from markdown_it import MarkdownIt
from site_data import all_csv

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
FRONTMATTER = re.compile(r"\A---\n.*?\n---\n", re.DOTALL)
COMMENT = re.compile(r"<!--.*?-->\n?", re.DOTALL)
MERMAID = re.compile(r'<pre><code class="language-mermaid">(.*?)</code></pre>', re.DOTALL)
SLIDE = re.compile(r"^## Slide (\d+): (.+)$", re.M)
PART_ROW = re.compile(r"^\| (\d) (.+?) \| (\d+)(?: to (\d+)| and (\d+))? \| (\d+) \|$", re.M)
H2 = re.compile(r"<h2>(.*?)</h2>", re.DOTALL)
TAG = re.compile(r"<[^>]+>")
LOCAL_LINK = re.compile(r'<a href="(?!https?://|#|[\w-]+\.html)[^"]*">(.*?)</a>', re.DOTALL)
BADGE = re.compile(r"<td>(PASS|FAIL|REPORT|SKIP|REVIEW)</td>")
TABS = [
    ("index.html", "Idea"),
    ("try.html", "Run and test"),
    ("architecture.html", "Architecture"),
    ("built.html", "How I built it"),
    ("practices.html", "Practices"),
]
HEADINGS = {
    "index.html": "Idea and technical framing",
    "try.html": "Run it, test it, review the data",
    "architecture.html": "Target architecture",
    "built.html": "How I built it",
    "practices.html": "Engineering practices for IN-01",
}
MD = MarkdownIt("commonmark", {"html": False}).enable("table")


def read(path: str) -> str:
    return COMMENT.sub("", FRONTMATTER.sub("", (ROOT / path).read_text(encoding="utf-8")))


def body_of(text: str) -> str:
    return re.sub(r"\A\s*# .+\n", "", text, count=1)


def md(text: str) -> str:
    out = MD.render(text)
    out = LOCAL_LINK.sub(r'<span class="ref">\1</span>', out)
    return BADGE.sub(r'<td><span class="badge \1">\1</span></td>', out)


def part_of(text: str, heading: str, level: str = "##") -> str:
    start = text.index(f"{level} {heading}")
    end = text.find(f"\n{level} ", start + 1)
    return text[start : end if end > 0 else len(text)]


def fold(summary: str, inner: str) -> str:
    inner = re.sub(r"<(/?)h2>", r"<\1h3>", inner)
    return f"<details><summary>{html.escape(summary)}</summary>{inner}</details>"


def data_block(name: str, csv_text: str, chart: str = "") -> str:
    extra = f' data-chart="{chart}"' if chart else ""
    return (
        f'<div class="csv" data-csv="{name}"{extra}></div>\n'
        f'<pre hidden class="csv" id="csv-{name}">{html.escape(csv_text)}</pre>\n'
        f'<p class="source">Data: <a href="data/{name}.csv">data/{name}.csv</a></p>'
    )


def author_links() -> str:
    rows = re.findall(r"^\| (\w+) \| (https://\S+) \|$", read("docs/author.md"), re.M)
    return "".join(f'<a href="{html.escape(u)}" target="_blank" rel="noopener">{n}</a>' for n, u in rows)


def parts_table() -> list[tuple[int, str, int, int, int]]:
    out = []
    for found in PART_ROW.finditer(read("docs/presentation/slides.md")):
        number, name, first, last, other, minutes = found.groups()
        out.append((int(number), name, int(first), int(last or other or first), int(minutes)))
    return out


def talk_card(part: int) -> str:
    text = read("docs/presentation/slides.md")
    matches = list(SLIDE.finditer(text))
    _, name, first, last, minutes = parts_table()[part - 1]
    slides = []
    for index, found in enumerate(matches):
        number = int(found.group(1))
        if not first <= number <= last:
            continue
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        body = md(text[found.start() : end].replace(f"## Slide {number}: ", "### ", 1))
        label = f"Slide {number} of {len(matches)}"
        slides.append(f'<section class="slide" data-part="Part {part}: {name}. {label}">{body}</section>')
    controls = (
        '<div class="controls"><button class="prev" type="button">Prev</button>'
        '<span class="counter" aria-live="polite"></span><button class="next" type="button">Next</button></div>'
    )
    head = f'<p class="talk-title">Talk points: part {part}, {minutes} min</p>'
    return f'<aside class="talk">{head}{controls}{"".join(slides)}</aside>'


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", TAG.sub("", text).lower()).strip("-")


def with_toc(body: str) -> tuple[str, str]:
    heads = [m.group(1) for m in H2.finditer(body)]
    body = H2.sub(lambda m: f'<h2 id="{slug(m.group(1))}">{m.group(1)}</h2>', body)
    items = "".join(f'<li><a href="#{slug(h)}">{TAG.sub("", h)}</a></li>' for h in heads)
    return body, f'<nav class="toc" aria-label="On this page"><p>On this page</p><ol>{items}</ol></nav>'


def page(file: str, title: str, body: str) -> str:
    number = next(i for i, (f, _) in enumerate(TABS, 1) if f == file)
    minutes = {p[0]: p[4] for p in parts_table()}
    nav = "".join(
        f'<a href="{f}"{" aria-current=page" if f == file else ""}><b>{i}</b> {label}'
        f" <small>{minutes[i]} min</small></a>"
        for i, (f, label) in enumerate(TABS, 1)
    )
    links = author_links()
    content, toc = with_toc(body)
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{number} {title} | Referral gap check</title><link rel="stylesheet" href="style.css"></head>
<body><header><div class="top"><a class="brand" href="index.html">Referral gap check</a>
<span class="label">Prototype. Synthetic data only.</span><span class="author">{links}</span></div>
<nav class="tabs">{nav}</nav></header>
<main><p class="kicker">Part {number} of {len(TABS)}, about {minutes[number]} min</p>
<h1>{HEADINGS[file]}</h1>{talk_card(number)}{toc}{content}</main>
<footer><span class="author">{links}</span><span>Built by <code>make site</code> from the repo.</span></footer>
<script src="site.js"></script></body></html>
"""


def idea(csvs: dict[str, str]) -> str:
    usage, readme = read("docs/usage.md"), read("README.md")
    return (
        md(body_of(read("docs/framing.md")))
        + data_block("key", csvs["key"])
        + md(part_of(usage, "What the service does").replace("What the service does", "How the check works", 1))
        + md(part_of(readme, "Intended purpose"))
    )


def masked_note(case_id: str, bundle: str) -> str:
    from bundle.adapter import load_bundle
    from privacy.mask import mask

    referral = load_bundle(ROOT / bundle)
    meds = "".join(f"<li>{html.escape(m.text)} ({m.status})</li>" for m in referral.medications) or "<li>None</li>"
    labs = "".join(f"<li>{html.escape(x.code)}, {x.effective}</li>" for x in referral.labs) or "<li>None</li>"
    text = html.escape(mask(referral.text, referral.identity).text)
    return (
        f'<template id="note-{case_id}"><h4>Referral text, masked</h4><blockquote>{text}</blockquote>'
        f"<h4>Medicines in the record</h4><ul>{meds}</ul><h4>Labs in the record</h4><ul>{labs}</ul></template>"
    )


def review(csvs: dict[str, str]) -> str:
    import yaml

    cases = yaml.safe_load((ROOT / "eval" / "cases.yaml").read_text(encoding="utf-8"))["cases"]
    notes = "".join(masked_note(c["id"], c["bundle"]) for c in cases)
    intro = (
        "## Review the synthetic data\n\nEach row is one labelled case of `eval/cases.yaml`, with the result of the"
        " last eval run in `eval/RESULTS.md`. A case passes when the model gives each expected status in all 5 runs."
        " Select a filter, or select a row to see the referral text with the personal data masked and the record."
    )
    return md(intro) + data_block("review", csvs["review"], chart="review") + notes


def strip_examples(node: Any) -> Any:
    if isinstance(node, dict):
        return {k: strip_examples(v) for k, v in node.items() if k not in ("examples", "example")}
    if isinstance(node, list):
        return [strip_examples(v) for v in node]
    return node


def openapi_schema() -> dict[str, Any]:
    from api.app import create_app

    with tempfile.TemporaryDirectory() as folder:
        env = {"AUDIT_HMAC_KEY": "site-build-only"}
        app = create_app(env=env, models=ROOT / "models.yaml", audit=Path(folder) / "audit.jsonl")
        return app.openapi()


def openapi_part(schema: dict[str, Any]) -> str:
    rows = ["| Method | Path | Body media types | Status codes | Swagger examples |", "|---|---|---|---|---|"]
    for path, methods in schema["paths"].items():
        for method, op in methods.items():
            content = op.get("requestBody", {}).get("content", {})
            names = sorted({n for c in content.values() for n in c.get("examples", {})})
            media = ", ".join(f"`{m}`" for m in content) or "none"
            codes = ", ".join(op.get("responses", {}))
            rows.append(f"| {method.upper()} | `{path}` | {media} | {codes} | {', '.join(names) or 'none'} |")
    text = (
        f"## OpenAPI\n\nThe API gives an OpenAPI {schema['openapi']} schema. The table comes from the schema of the"
        " code. The file [openapi.json](openapi.json) is the same schema without the example bodies. When"
        " `make api` runs, Swagger is at `127.0.0.1:8000/docs` and the full schema at `/openapi.json`.\n\n"
    )
    return md(text + "\n".join(rows))


def demo_panels() -> str:
    folder = ROOT / "site" / "demo"
    files = sorted(folder.glob("step-*.txt")) if folder.is_dir() else []
    panels = "".join(
        f'<h4>{f.stem}</h4><pre class="terminal">{html.escape(f.read_text(encoding="utf-8"))}</pre>' for f in files
    )
    return fold("Saved demo output: the 5 steps with the local model", panels) if files else ""


def try_tab(csvs: dict[str, str], schema: dict[str, Any]) -> str:
    usage = read("docs/usage.md")
    evals = (
        md("Each number comes from `eval/RESULTS.md`, `eval/cases.yaml` and `models.yaml`.")
        + data_block("evals", csvs["evals"])
        + md("#### Models")
        + data_block("models", csvs["models"])
        + md(body_of(read("eval/evidence.md")))
    )
    return "".join(
        [
            md(part_of(usage, "Before you start")),
            md(part_of(usage, "Test it")),
            review(csvs),
            md(part_of(usage, "Use the CLI")),
            md(part_of(usage, "Use the API")),
            openapi_part(schema),
            md("## Eval results and models"),
            fold("All eval metrics, the models and the evidence page", evals),
            demo_panels(),
        ]
    )


def diagrams(out: str, figure: bool) -> str:
    parts = MERMAID.split(out)
    result = [parts[0]]
    for index in range(1, len(parts), 2):
        source = parts[index]
        if figure and index == 1:
            img = '<img src="target-architecture.svg" alt="Target product: EHR, check service, mask, AI Gateway">'
            result.append(f"<figure>{img}</figure>" + fold("Diagram source (Mermaid)", f"<pre>{source}</pre>"))
        else:
            result.append(f'<pre class="diagram">{source}</pre>')
        result.append(parts[index + 1])
    return "".join(result)


def architecture() -> str:
    text = body_of(read("docs/architecture.md"))
    adr_part = part_of(text, "ADR")
    before, after = text.split(adr_part)
    adr = read("docs/adr/0001-rules-decide-model-extracts.md").replace("# ADR", "### ADR", 1)
    adr = re.sub(r"^## ", "#### ", adr, flags=re.M)
    box = '<section class="adr">' + md(adr) + "</section>"
    return (
        diagrams(md(before), figure=True)
        + md("## ADR\n\nThe most important decision of the build:")
        + box
        + md(adr_part.replace("## ADR", "The other records:", 1))
        + diagrams(md(after), figure=False)
    )


def built(csvs: dict[str, str]) -> str:
    log, hours = read("docs/history/ai-work-log.md"), read("docs/history/hours.md")
    tools = re.sub(r"^(#{1,5}) ", r"\1# ", read("docs/history/tools.md"), flags=re.M)
    timeline = (
        "## Timeline\n\nEach bar is one stage of the timed build. The light bar is the planned time and the dark"
        " bar is the measured time. The times come from `docs/history/timetable.md`, in UTC."
    )
    table = log[log.index("| #") : log.index("\n## Where AI was wrong")]
    return "".join(
        [
            md(timeline),
            data_block("timeline", csvs["timeline"], chart="timeline"),
            md(part_of(hours, "The timed build")),
            md(tools.replace("## Tools", "## Tools and their jobs", 1)),
            md(part_of(log, "Where AI was wrong")),
            md(part_of(log, "What I did not let AI do")),
            md(part_of(log, "Reflection")),
            md(part_of(read("docs/usage.md"), "How the kit helped to build it")),
            md("## The full AI work log"),
            fold("Each row of the work log", md(table)),
        ]
    )


def demote(text: str) -> str:
    return re.sub(r"^(#{1,5}) ", r"\1# ", text, flags=re.M)


def faq() -> str:
    text = read("docs/faq.md")
    head, *groups = text.split("\n## ")
    folds = "".join(fold(g.split("\n", 1)[0], md(g.split("\n", 1)[1])) for g in groups)
    return md(demote(head)) + folds


def practices() -> str:
    text = body_of(read("docs/guardrails.md"))
    team = part_of(text, "The 4 team situations")
    signals = part_of(team, "How we know the practices work", "###")
    reordered = team.replace(signals, "") + "\n" + signals.replace("### ", "## ", 1)
    return md(text.replace(team, reordered)) + md(demote(read("docs/dx.md"))) + faq()


def build(out: Path) -> list[Path]:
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
    bodies = {
        "index.html": idea(csvs),
        "try.html": try_tab(csvs, schema),
        "architecture.html": architecture(),
        "built.html": built(csvs),
        "practices.html": practices(),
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
