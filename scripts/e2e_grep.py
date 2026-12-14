from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

PREFIXES = ("@page:", "@ds:")


def selection(plan: object) -> str:
    if not isinstance(plan, dict) or plan.get("full") is not False:
        return "all"
    tags = plan.get("e2e")
    if not isinstance(tags, list) or tags == ["all"]:
        return "all"
    if not all(isinstance(tag, str) and tag.startswith(PREFIXES) for tag in tags):
        return "all"
    if not tags:
        return "none"
    return "(?:" + "|".join(re.escape(tag) for tag in sorted(set(tags))) + r")(?=\s|$)"


def read(path: Path) -> object:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Print the Playwright grep of out/plan.json, or all, or none.")
    parser.add_argument("plan", type=Path, nargs="?", default=Path("out/plan.json"))
    args = parser.parse_args(argv)
    sys.stdout.write(selection(read(args.plan)) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
