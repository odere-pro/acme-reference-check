from __future__ import annotations

import argparse
import csv
import html
import io
import json
import re
import tempfile
from collections.abc import Callable
from pathlib import Path
from typing import Any

import site_charts
import yaml
from build_site import ROOT, Widgets, after_heading, csv_block, csv_link, file_url, md, part_of, read
from site_code import colour_json, colour_shell

STATUSES = ("present", "missing", "unclear", "stated_absent", "conflict", "outdated")
MAKE_TARGET = re.compile(r"^([\w-]+):.*?## (.+)$", re.M)
TARGET_S = re.compile(r"Target (\d+(?:\.\d+)?) s or less")
RESULT_ORDER = ["Pass", "Too slow", "Fail", "Not measured"]
RETENTION = (
    "**Retention:** `zdr` is zero data retention. The provider keeps no copy of the prompt or the answer. "
    "`local` means that the data never leaves this computer."
)
SVG_TITLE = re.compile(r"<title>(.*?)</title>")
SVG_ID = re.compile(r'\b(id)="([\w-]+)"')
SVG_REF = re.compile(r"url\(#([\w-]+)\)")
QA = re.compile(r"^\*\*(.+?)\*\*\n(.+?)(?=\n\n|\Z)", re.M | re.S)


def rows(text: str) -> list[dict[str, str]]:
    return list(csv.DictReader(io.StringIO(text)))


def code(text: str) -> str:
    return colour_shell(f'<pre><code class="language-bash">{html.escape(text)}</code></pre>')


def masked_json(node: Any, hide: Callable[[str], str]) -> Any:
    if isinstance(node, dict):
        return {key: masked_json(value, hide) for key, value in node.items()}
    if isinstance(node, list):
        return [masked_json(value, hide) for value in node]
    return hide(node) if isinstance(node, str) else node


def note_parts(bundle: str) -> dict[str, Any]:
    from bundle.adapter import load_bundle
    from privacy.mask import mask

    referral = load_bundle(ROOT / bundle)
    return {
        "text": str(mask(referral.text, referral.identity).text),
        "medications": [{"text": m.text, "status": m.status} for m in referral.medications],
        "labs": [{"code": x.code, "effective": x.effective.isoformat()} for x in referral.labs],
    }


def masked_note(case_id: str, bundle: str) -> str:
    from bundle.adapter import load_bundle
    from privacy.mask import mask

    note = note_parts(bundle)
    referral = load_bundle(ROOT / bundle)
    meds = "".join(f"<li>{html.escape(m['text'])} ({m['status']})</li>" for m in note["medications"]) or "<li>None</li>"
    labs = "".join(f"<li>{html.escape(x['code'])}, {x['effective']}</li>" for x in note["labs"]) or "<li>None</li>"
    text = html.escape(note["text"])
    raw = json.loads((ROOT / bundle).read_text(encoding="utf-8"))
    shown = masked_json(raw, lambda value: str(mask(value, referral.identity).text))
    source = colour_json(json.dumps(shown, indent=2, ensure_ascii=False))
    return (
        f'<template id="note-{case_id}"><div class="case-view"><div><h4>Referral text, masked</h4>'
        f"<blockquote>{text}</blockquote><h4>Medicines in the record</h4><ul>{meds}</ul>"
        f"<h4>Labs in the record</h4><ul>{labs}</ul></div><div><h4>Input: the FHIR bundle, masked</h4>"
        f'<pre class="bundle"><code class="language-json">{source}</code></pre></div></div></template>'
    )


def review(csv_text: str) -> str:
    cases = yaml.safe_load((ROOT / "eval" / "cases.yaml").read_text(encoding="utf-8"))["cases"]
    return csv_block("review", csv_text, chart="review") + "".join(masked_note(c["id"], c["bundle"]) for c in cases)


def strip_examples(node: Any) -> Any:
    if isinstance(node, dict):
        return {k: strip_examples(v) for k, v in node.items() if k not in ("examples", "example")}
    if isinstance(node, list):
        return [strip_examples(v) for v in node]
    return node


def openapi_schema() -> dict[str, Any]:
    from api.app import create_app

    with tempfile.TemporaryDirectory() as folder:
        env = {
            "AUDIT_HMAC_KEY": "site-build-only-key",
            "AUDIT_HMAC_KEY_ID": "k-site",
            "REFGAP_AUTH_MODE": "basic",
            "REFGAP_API_USER": "site",
            "REFGAP_API_PASSWORD": "site-build-only-password",
        }
        app = create_app(env=env, models=ROOT / "models.yaml", audit=Path(folder) / "audit.jsonl")
        return app.openapi()


def openapi_part(schema: dict[str, Any]) -> str:
    lines = ["| Method | Path | Body media types | Status codes |", "|---|---|---|---|"]
    for path, methods in schema["paths"].items():
        for method, op in methods.items():
            media = ", ".join(f"`{m}`" for m in op.get("requestBody", {}).get("content", {})) or "none"
            lines.append(f"| {method.upper()} | `{path}` | {media} | {', '.join(op.get('responses', {}))} |")
    note = f"The table comes from the OpenAPI {schema['openapi']} schema of the code: [openapi.json](openapi.json)."
    return md("\n".join(lines) + "\n\n" + note)


def cli_rows() -> list[dict[str, str]]:
    from api.main import HOST, PORT
    from cli.main import _parser

    sub = next(a for a in _parser()._actions if isinstance(a, argparse._SubParsersAction))
    out = []
    for name, command in sub.choices.items():
        for action in (a for a in command._actions if a.dest != "help"):
            option = ", ".join(action.option_strings) or action.dest
            default = action.default if isinstance(action.default, str | Path) else ""
            shown = Path(default).relative_to(ROOT) if str(default).startswith(str(ROOT)) else default
            out.append(
                {"command": f"refgap {name}", "option": option, "default": str(shown), "help": action.help or ""}
            )
    api = "Starts the test API. Swagger is at `/docs` with `REFGAP_API_DOCS=on`"
    return [*out, {"command": "refgap-api", "option": "none", "default": f"{HOST}:{PORT}", "help": api}]


def cli_exit_lines() -> list[str]:
    return [line for line in part_of(read("docs/usage.md"), "Use the CLI").splitlines() if line.startswith("|")]


def cli_reference() -> str:
    lines = ["| Command | Option | Default | What it is |", "|---|---|---|---|"]
    for r in cli_rows():
        option = r["option"] if r["option"] == "none" else f"`{r['option']}`"
        default = f"`{r['default']}`" if r["default"] else ""
        lines.append(f"| `{r['command']}` | {option} | {default} | {r['help']} |")
    return md("\n".join(lines)) + md("Exit codes of `refgap check`:\n\n" + "\n".join(cli_exit_lines()), "docs")


def make_rows() -> list[dict[str, str]]:
    found = MAKE_TARGET.findall((ROOT / "Makefile").read_text(encoding="utf-8"))
    return [{"target": t, "help": h} for t, h in found]


def make_targets() -> str:
    lines = ["| Target | What it does |", "|---|---|"] + [
        f"| `make {r['target']}` | {r['help'].replace('|', '/').replace('<', chr(92) + '<')} |" for r in make_rows()
    ]
    return md("\n".join(lines))


def pull_ids() -> dict[str, Any]:
    raw = yaml.safe_load((ROOT / "models.yaml").read_text(encoding="utf-8"))
    local = [n for n, m in raw["models"].items() if m["route"] == "local"]
    primary = raw["routes"]["local"]["default_model"]
    ids = {n: raw["models"][n]["id"] for n in local}
    return {"primary": ids[primary], "others": [ids[n] for n in local if n != primary]}


def pulls() -> str:
    found = pull_ids()
    others = "\n".join(f"ollama pull {i}" for i in found["others"])
    return code(f"ollama pull {found['primary']}") + md("The other local models of `models.yaml`:") + code(others)


def figure(name: str) -> str:
    svg = (ROOT / "docs" / "diagrams" / f"{name}.svg").read_text(encoding="utf-8").strip()
    title = SVG_TITLE.search(svg)
    alt = html.escape(title.group(1) if title else name)
    svg = SVG_ID.sub(lambda m: f'{m[1]}="{name}-{m[2]}"', svg)
    svg = SVG_REF.sub(lambda m: f"url(#{name}-{m[1]})", svg)
    return f'<figure class="diagram" id="figure-{name}">{svg}<figcaption>{alt}</figcaption></figure>'


def nfr_parts() -> dict[str, Any]:
    part = after_heading(part_of(read("docs/architecture.md"), "NFR table"))
    table, sources = part.split("### NFR sources")
    return {"table": table, "sources": list(dict.fromkeys(re.findall(r"`([\w./@-]+)`", sources)))}


def nfr() -> str:
    found = nfr_parts()
    cells = (
        md(found["table"], "docs")
        .replace("<td>Target: ", "<td><b>Target:</b> ")
        .replace(". Measured: ", ".<br><b>Measured:</b> ")
    )
    return cells + md("Sources: " + ", ".join(f"`{p}`" for p in found["sources"]) + ".", "docs")


def latency_target() -> float:
    target = TARGET_S.search(part_of(read("docs/architecture.md"), "Latency budget", "###"))
    if target is None:
        raise ValueError("docs/architecture.md: the latency budget has no target")
    return float(target.group(1))


def latency(csvs: dict[str, str]) -> str:
    p95 = next(r["model"] for r in rows(csvs["key"]) if r["metric"] == "p95_latency_s")
    return site_charts.latency(rows(csvs["latency"]), latency_target(), float(p95)) + csv_link("latency")


MODEL_COLUMNS = (
    ("name", "Model", "name"),
    ("route", "Route", ""),
    ("role", "Role", ""),
    ("open_weights", "Open weights", ""),
    ("maker", "Maker", ""),
    ("retention", "Retention", ""),
    ("usd_in", "USD in / 1M", "num"),
    ("usd_out", "USD out / 1M", "num"),
    ("why", "Why", "why"),
)
RESULT_BADGE = {"Pass": "PASS", "Fail": "FAIL", "Too slow": "REVIEW", "Not measured": "SKIP"}


def model_cell(key: str, value: str, kind: str) -> str:
    text = html.escape(value)
    if kind == "name":
        return f'<td class="name"><code>{text}</code></td>'
    if key == "result":
        return f'<td><span class="badge {RESULT_BADGE.get(value, "SKIP")}">{text}</span></td>'
    return f'<td class="{kind}">{text}</td>' if kind else f"<td>{text}</td>"


def model_table(models: list[dict[str, str]], columns: tuple[tuple[str, str, str], ...]) -> str:
    head = "".join(f'<th class="{kind}">{label}</th>' if kind else f"<th>{label}</th>" for _, label, kind in columns)
    body = "".join(
        "<tr>" + "".join(model_cell(key, m[key], kind) for key, _, kind in columns) + "</tr>" for m in models
    )
    return f'<table class="models"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>'


def model_lists(models: list[dict[str, str]]) -> str:
    passed = [m for m in models if m["result"] == "Pass"]
    failed = sorted((m for m in models if m["result"] != "Pass"), key=lambda m: RESULT_ORDER.index(m["result"]))
    failed_columns = (("name", "Model", "name"), ("result", "Result", ""), ("why", "Why", "why"))
    return (
        model_table(passed, MODEL_COLUMNS)
        + md(RETENTION)
        + "<h3>Models that do not pass</h3>"
        + model_table(failed, failed_columns)
        + csv_link("models")
    )


def inline(text: str) -> str:
    return md(text, "docs").strip().removeprefix("<p>").removesuffix("</p>")


TODO_GROUPS = (
    ("The project", ("", "spec", "docs")),
    ("The code", ("src", "src/audit", "src/bundle", "src/cli", "src/config", "src/extract")),
    (
        "More code",
        (
            "src/gateway",
            "src/kernel",
            "src/merge",
            "src/observe",
            "src/pipeline",
            "src/privacy",
            "src/resilience",
            "src/secure",
            "src/rules",
            "src/validate",
        ),
    ),
    ("Data and eval", ("data", "eval")),
    (
        "The site",
        (
            "web",
            "web/src/features/presentation",
            "web/src/features/overview",
            "web/src/features/try",
            "web/src/features/architecture",
            "web/src/features/practices",
            "web/src/features/data-review",
            "web/src/features/reference",
            "web/src/features/backlog",
            "web/src/features/faq",
            "web/src/features/docs-pages",
        ),
    ),
)
TODO_POINTED = ("src/api",)


def todo_rows(folder: str) -> list[tuple[str, str]]:
    text = read(f"{folder}/TODO.md" if folder else "TODO.md")
    rows = [line.strip().strip("|").split(" | ") for line in text.splitlines() if line.startswith("| ")]
    return [(r[0].strip(), r[1].strip()) for r in rows[1:] if len(r) >= 2]


def todo_groups() -> list[dict[str, Any]]:
    return [
        {
            "title": title,
            "items": [
                {"folder": f or "root", "source": f"{f}/TODO.md" if f else "TODO.md", "base": f or ".", "item": i}
                for f in folders
                for i, _ in todo_rows(f)
            ],
        }
        for title, folders in TODO_GROUPS
    ]


def todo_items(folder: str) -> str:
    source = f"{folder}/TODO.md" if folder else "TODO.md"
    label = html.escape(folder or "root")
    target = f'<a href="{file_url(source)}" target="_blank" rel="noopener"><code>{label}</code></a>'
    base = folder or "."
    return "".join(
        f'<li class="todo">{target}: {md(item, base).strip().removeprefix("<p>").removesuffix("</p>")}</li>'
        for item, _ in todo_rows(folder)
    )


def todos() -> str:
    return "".join(
        f'<h2>{title}</h2><ul class="todos">' + "".join(todo_items(folder) for folder in folders) + "</ul>"
        for title, folders in TODO_GROUPS
    )


def faq_items() -> list[dict[str, Any]]:
    _, *groups = read("docs/faq.md").split("\n## ")
    items: list[dict[str, Any]] = []
    for group in groups:
        role, body = group.split("\n", 1)
        for question, answer in QA.findall(body):
            items.append({"number": len(items) + 1, "role": role, "question": question, "answer": answer})
    return items


def faq() -> str:
    out, role = [], ""
    for i in faq_items():
        if i["role"] != role:
            role = i["role"]
            out.append(f"<h2>{html.escape(role)}</h2>")
        out.append(
            f'<div class="qa"><p class="q"><b>Q{i["number"]}:</b> {inline(i["question"])}</p>'
            f'<p class="a"><b>A{i["number"]}:</b> {inline(i["answer"])}</p></div>'
        )
    return "".join(out)


def patterns_md() -> str:
    part = part_of(read("docs/patterns.md"), "Patterns on the diagrams")
    return "\n".join(line for line in part.splitlines() if line.startswith("|"))


def patterns() -> str:
    return md(patterns_md(), "docs")


def pattern_why_md() -> str:
    part = part_of(read("docs/patterns.md"), "Pattern map")
    rows = [line.strip("|").split(" | ") for line in part.splitlines() if line.startswith("| ")][1:]
    table = ["| Pattern | Why | Decision |", "|---|---|---|"]
    table += [f"| {r[0].strip()} | {r[1].strip()} | {r[3].strip()} |" for r in rows]
    return "\n".join(table)


def pattern_why() -> str:
    return "<h3>Why each pattern</h3>" + md(pattern_why_md(), "docs")


def sidecar_md() -> str:
    return after_heading(part_of(read("docs/system-design.md"), "The sidecar and the kernel", "####"))


def sidecar() -> str:
    return "<h3>The sidecar and the kernel</h3>" + md(sidecar_md(), "docs")


def legend() -> str:
    chips = "".join(f'<span class="status {s}">{s}</span>' for s in STATUSES)
    return f'<p class="legend status-legend">{chips}</p>'


def usage_parts() -> dict[str, str]:
    usage = read("docs/usage.md")
    parts = (("tests", "Test it"), ("api", "Use the API"))
    return {name: after_heading(part_of(usage, heading)) for name, heading in parts}


def widgets(csvs: dict[str, str], schema: dict[str, Any]) -> Widgets:
    def chart(name: str, draw: Any) -> str:
        return str(draw(rows(csvs[name]))) + csv_link(name)

    usage = usage_parts()
    return {
        "tiles": lambda _: chart("key", site_charts.tiles),
        "legend": lambda _: legend(),
        "pulls": lambda _: pulls(),
        "models": lambda _: model_lists(rows(csvs["models"])),
        "tests": lambda _: md(usage["tests"], "docs"),
        "cli": lambda _: cli_reference(),
        "make": lambda _: make_targets(),
        "openapi": lambda _: openapi_part(schema),
        "api": lambda _: md(usage["api"], "docs"),
        "review": lambda _: review(csvs["review"]),
        "evals": lambda _: csv_block("evals", csvs["evals"]),
        "diagram": figure,
        "nfr": lambda _: nfr(),
        "latency": lambda _: latency(csvs),
        "signals": lambda _: chart("signals", site_charts.bullets),
        "faq": lambda _: faq(),
        "patterns": lambda _: patterns(),
        "pattern_why": lambda _: pattern_why(),
        "sidecar": lambda _: sidecar(),
        "todos": lambda _: todos(),
    }
