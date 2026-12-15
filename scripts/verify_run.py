from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import tomllib
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

import e2e_grep
import select_tests

ROOT = Path(__file__).resolve().parents[1]
PLAN = ROOT / "out" / "plan.json"
PLAYWRIGHT = ROOT / "web" / "node_modules" / ".bin" / "playwright"
LINTS = (
    "lint",
    "lint-code",
    "lint-tests",
    "lint-style",
    "lint-frontmatter",
    "lint-structure",
    "lint-context",
    "lint-layers",
    "type",
    "pii-scan",
    "secrets",
    "docs",
    "regcheck",
)
Runner = Callable[[Sequence[str]], int]
Clock = Callable[[], float]


def read_plan(path: Path) -> dict[str, Any] | None:
    try:
        plan = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return plan if isinstance(plan, dict) else None


def python_selection(plan: dict[str, Any] | None) -> str:
    if plan is None or plan.get("full") is not False:
        return "full"
    paths = plan.get("python")
    if not isinstance(paths, list) or not all(isinstance(p, str) and p for p in paths):
        return "full"
    return " ".join(paths) or "none"


def vitest_selection(plan: dict[str, Any] | None) -> str:
    if plan is None or plan.get("full") is not False:
        return "full"
    if plan.get("vitest") is False:
        return "skip"
    reasons = plan.get("reasons")
    if not isinstance(reasons, list) or not all(isinstance(r, dict) for r in reasons):
        return "all"
    outside = [r for r in reasons if "vitest" in r.get("selects", []) and not str(r.get("path", "")).startswith("web/")]
    return "all" if outside else "changed"


def why(
    path: str, base: str, root: Path = ROOT, importers: select_tests.Importers | None = None
) -> list[dict[str, Any]]:
    rel = Path(os.path.relpath(Path(path).resolve(), root.resolve())).as_posix()
    table = tomllib.loads((root / "devkit.toml").read_text(encoding="utf-8")).get("select", {})
    selector = select_tests.Selector(root, table, importers or select_tests.grimp_importers(root))
    return selector.plan([rel], base).reasons


def make(target: str, *args: str) -> list[str]:
    return ["make", "--no-print-directory", target, *args]


def run_steps(
    base: str, full: bool, runner: Runner, clock: Clock, plan_path: Path, playwright: bool
) -> list[tuple[str, float, str]]:
    scope = [f"BASE={base}"] + (["FULL=1"] if full else [])
    rows: list[tuple[str, float, str]] = []

    def step(name: str, command: list[str]) -> None:
        start = clock()
        code = runner(command)
        rows.append((name, clock() - start, "PASS" if code == 0 else "FAIL"))

    step("plan", make("plan", *scope))
    for target in LINTS:
        step(target, make(target))
    step("test-changed", make("test-changed", *scope))
    step("web-test-changed", make("web-test-changed", *scope))
    selection = e2e_grep.selection(read_plan(plan_path))
    if selection != "none" and playwright:
        step("web-e2e-changed", make("web-e2e-changed"))
    else:
        rows.append(("web-e2e-changed", 0.0, "SKIP"))
    return rows


def table(rows: list[tuple[str, float, str]]) -> str:
    lines = [f"{'step':<20} {'seconds':>8}  result"]
    lines += [f"{name:<20} {seconds:>8.1f}  {result}" for name, seconds, result in rows]
    failed = sum(result == "FAIL" for _, _, result in rows)
    total = sum(seconds for _, seconds, _ in rows)
    lines.append(f"{'total':<20} {total:>8.1f}  {'FAIL' if failed else 'PASS'} ({failed} failed)")
    return "\n".join(f"verify: {line}" for line in lines)


def call(command: Sequence[str]) -> int:
    return subprocess.run(list(command), cwd=ROOT, check=False).returncode


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Read out/plan.json for the change-scoped targets, and run make verify."
    )
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("python")
    sub.add_parser("vitest")
    explain = sub.add_parser("why")
    explain.add_argument("file")
    explain.add_argument("--base", default="origin/main")
    run = sub.add_parser("run")
    run.add_argument("--base", default="origin/main")
    run.add_argument("--full", action="store_true")
    run.add_argument("--no-e2e", action="store_true")
    args = parser.parse_args(argv)
    if args.command == "python":
        print(python_selection(read_plan(PLAN)))
    elif args.command == "vitest":
        print(vitest_selection(read_plan(PLAN)))
    elif args.command == "why":
        for reason in why(args.file, args.base):
            print(f"why: {reason['path']} [{reason['rule']}] -> {', '.join(reason['selects']) or 'no test'}")
    else:
        rows = run_steps(args.base, args.full, call, time.monotonic, PLAN, PLAYWRIGHT.exists() and not args.no_e2e)
        print(table(rows))
        return int(any(result == "FAIL" for _, _, result in rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
