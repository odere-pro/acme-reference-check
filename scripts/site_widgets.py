from __future__ import annotations

import argparse
import json
import re
import tempfile
from collections.abc import Callable
from pathlib import Path
from typing import Any

import yaml
from site_source import ROOT, after_heading, part_of, read

STATUSES = ("present", "missing", "unclear", "stated_absent", "conflict", "outdated")
MAKE_TARGET = re.compile(r"^([\w-]+):.*?## (.+)$", re.M)
TARGET_S = re.compile(r"Target (\d+(?:\.\d+)?) s or less")
QA = re.compile(r"^\*\*(.+?)\*\*\n(.+?)(?=\n\n|\Z)", re.M | re.S)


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
    raw = json.loads((ROOT / bundle).read_text(encoding="utf-8"))
    shown = masked_json(raw, lambda value: str(mask(value, referral.identity).text))
    return {
        "text": str(mask(referral.text, referral.identity).text),
        "medications": [{"text": m.text, "status": m.status} for m in referral.medications],
        "labs": [{"code": x.code, "effective": x.effective.isoformat()} for x in referral.labs],
        "bundle": json.dumps(shown, indent=2, ensure_ascii=False),
    }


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


def make_rows() -> list[dict[str, str]]:
    found = MAKE_TARGET.findall((ROOT / "Makefile").read_text(encoding="utf-8"))
    return [{"target": t, "help": h} for t, h in found]


def pull_ids() -> dict[str, Any]:
    raw = yaml.safe_load((ROOT / "models.yaml").read_text(encoding="utf-8"))
    local = [n for n, m in raw["models"].items() if m["route"] == "local"]
    primary = raw["routes"]["local"]["default_model"]
    ids = {n: raw["models"][n]["id"] for n in local}
    return {"primary": ids[primary], "others": [ids[n] for n in local if n != primary]}


def nfr_parts() -> dict[str, Any]:
    part = after_heading(part_of(read("docs/architecture.md"), "NFR table"))
    table, sources = part.split("### NFR sources")
    return {"table": table, "sources": list(dict.fromkeys(re.findall(r"`([\w./@-]+)`", sources)))}


def latency_target() -> float:
    target = TARGET_S.search(part_of(read("docs/architecture.md"), "Latency budget", "###"))
    if target is None:
        raise ValueError("docs/architecture.md: the latency budget has no target")
    return float(target.group(1))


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
            "web/src",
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
            "web/packages/ui/workbench",
            "web/packages/ui/behaviours",
            "web/packages/ui/cli",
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


def faq_items() -> list[dict[str, Any]]:
    _, *groups = read("docs/faq.md").split("\n## ")
    items: list[dict[str, Any]] = []
    for group in groups:
        role, body = group.split("\n", 1)
        for question, answer in QA.findall(body):
            items.append({"number": len(items) + 1, "role": role, "question": question, "answer": answer})
    return items


def patterns_md() -> str:
    part = part_of(read("docs/patterns.md"), "Patterns on the diagrams")
    return "\n".join(line for line in part.splitlines() if line.startswith("|"))


def pattern_why_md() -> str:
    part = part_of(read("docs/patterns.md"), "Pattern map")
    rows = [line.strip("|").split(" | ") for line in part.splitlines() if line.startswith("| ")][1:]
    table = ["| Pattern | Why | Decision |", "|---|---|---|"]
    table += [f"| {r[0].strip()} | {r[1].strip()} | {r[3].strip()} |" for r in rows]
    return "\n".join(table)


def sidecar_md() -> str:
    return after_heading(part_of(read("docs/system-design.md"), "The sidecar and the kernel", "####"))


def usage_parts() -> dict[str, str]:
    usage = read("docs/usage.md")
    parts = (("tests", "Test it"), ("api", "Use the API"))
    return {name: after_heading(part_of(usage, heading)) for name, heading in parts}
