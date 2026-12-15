from __future__ import annotations

import argparse
import csv
import io
import json
import sys
from pathlib import Path
from typing import Any

import yaml
from build_site import BRANCH, ROOT, author_rows, repo_url
from site_data import SEPARATOR, all_csv, table_rows
from site_widgets import (
    cli_exit_lines,
    cli_rows,
    faq_items,
    make_rows,
    note_parts,
    openapi_schema,
    pull_ids,
    strip_examples,
    todo_groups,
)

OUT = ROOT / "web" / "src" / "data"
CSV_SETS = ("models", "evals", "key", "review", "cases", "latency", "signals")
DATASETS = (*CSV_SETS, "openapi", "make", "cli", "pulls", "todos", "faq", "notes", "author")
EXIT_FIELDS = ("case", "code", "output")
VARIABLE_FIELDS = ("variable", "option", "empty")


def cli_data() -> dict[str, Any]:
    lines = cli_exit_lines()
    starts = [i - 1 for i, line in enumerate(lines) if SEPARATOR.match(line)]
    ends = [*starts[1:], len(lines)]
    exits, variables = (table_rows("\n".join(lines[a:b])) for a, b in zip(starts, ends, strict=True))
    return {
        "options": cli_rows(),
        "exits": [dict(zip(EXIT_FIELDS, r, strict=True)) for r in exits[1:]],
        "variables": [dict(zip(VARIABLE_FIELDS, r, strict=True)) for r in variables[1:]],
    }


def notes() -> dict[str, Any]:
    cases = yaml.safe_load((ROOT / "eval" / "cases.yaml").read_text(encoding="utf-8"))["cases"]
    return {c["id"]: note_parts(c["bundle"]) for c in cases}


def datasets(csvs: dict[str, str]) -> dict[str, Any]:
    return {
        **{name: list(csv.DictReader(io.StringIO(csvs[name]))) for name in CSV_SETS},
        "openapi": strip_examples(openapi_schema()),
        "make": make_rows(),
        "cli": cli_data(),
        "pulls": pull_ids(),
        "todos": todo_groups(),
        "faq": faq_items(),
        "notes": notes(),
        "author": {"repo": repo_url(), "branch": BRANCH, "links": [{"name": n, "url": u} for n, u in author_rows()]},
    }


def export(out: Path) -> list[Path]:
    out.mkdir(parents=True, exist_ok=True)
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
    written = export(args.out)
    print(f"site_export: {len(written)} files in {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
