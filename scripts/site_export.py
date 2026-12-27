from __future__ import annotations

import argparse
import csv
import io
import json
import sys
from pathlib import Path
from typing import Any

import yaml
from site_data import all_csv
from site_source import BRANCH, PAGES, PARTS, ROOT, TALK_MINUTES, author_rows, read, read_minutes, repo_url
from site_widgets import (
    STATUSES,
    cli_rows,
    faq_items,
    latency_target,
    make_rows,
    nfr_parts,
    note_parts,
    openapi_schema,
    pattern_why_md,
    patterns_md,
    pull_ids,
    sidecar_md,
    strip_examples,
    usage_parts,
)

OUT = ROOT / "web" / "src" / "data"
TABLE_SETS = ("models", "evals", "key", "review", "latency")
CSV_SETS = ("evals", "review")
DATASETS = (
    *TABLE_SETS,
    "openapi",
    "make",
    "cli",
    "pulls",
    "faq",
    "notes",
    "author",
    "parts",
    "architecture",
    "data_review",
    "usage",
)


def cli_data() -> dict[str, Any]:
    return {"options": cli_rows()}


def notes() -> dict[str, Any]:
    cases = yaml.safe_load((ROOT / "eval" / "cases.yaml").read_text(encoding="utf-8"))["cases"]
    return {c["id"]: note_parts(c["bundle"]) for c in cases}


def parts() -> list[dict[str, Any]]:
    return [
        {"name": n, "label": label, "minutes": TALK_MINUTES.get(n, read_minutes(read(f"{PAGES}/{n}.md")))}
        for n, label in PARTS
    ]


def datasets(csvs: dict[str, str]) -> dict[str, Any]:
    return {
        **{name: list(csv.DictReader(io.StringIO(csvs[name]))) for name in TABLE_SETS},
        "openapi": strip_examples(openapi_schema()),
        "make": make_rows(),
        "cli": cli_data(),
        "pulls": pull_ids(),
        "faq": faq_items(),
        "notes": notes(),
        "author": {"repo": repo_url(), "branch": BRANCH, "links": [{"name": n, "url": u} for n, u in author_rows()]},
        "parts": parts(),
        "architecture": {
            "latency_target_s": latency_target(),
            "nfr": nfr_parts(),
            "patterns": patterns_md(),
            "pattern_why": pattern_why_md(),
            "sidecar": sidecar_md(),
        },
        "data_review": {"statuses": list(STATUSES)},
        "usage": usage_parts(),
    }


def export(out: Path, clean: bool = False) -> list[Path]:
    out.mkdir(parents=True, exist_ok=True)
    for old in [*out.glob("*.json"), *out.glob("*.csv")] if clean else []:
        old.unlink()
    csvs = all_csv(ROOT)
    written = []
    for name in CSV_SETS:
        path = out / f"{name}.csv"
        path.write_text(csvs[name], encoding="utf-8")
        written.append(path)
    for name, value in datasets(csvs).items():
        path = out / f"{name}.json"
        path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        written.append(path)
    return written


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Write the site data as JSON and CSV for the Astro build.")
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args(argv)
    written = export(args.out, clean=args.out.resolve() == OUT.resolve())
    print(f"site_export: {len(written)} files in {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
