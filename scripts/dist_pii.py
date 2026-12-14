from __future__ import annotations

import argparse
import sys
from pathlib import Path

from devkit_privacy.policy import Policy

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
DIST = "web/dist"
TEXT = (".html", ".json", ".csv", ".js", ".css", ".txt", ".xml")


def scan(root: Path, dist: Path) -> list[tuple[str, int, str]]:
    policy = Policy.for_root(root)
    hits: list[tuple[str, int, str]] = []
    for path in sorted(p for p in dist.rglob("*") if p.is_file() and p.suffix in TEXT):
        lines = path.read_text(encoding="utf-8").splitlines()
        name = path.relative_to(dist).as_posix()
        hits += [(name, n, kind) for n, line in enumerate(lines, 1) for kind in policy.kinds_in(line)]
    return hits


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Find PII-shaped strings in the built site, by place only.")
    parser.add_argument("--dist", type=Path, default=ROOT / DIST)
    args = parser.parse_args(argv)
    if not (args.dist / "index.html").is_file():
        print(f"dist-pii: {args.dist} has no index.html: run make web-build first")
        return 2
    hits = scan(ROOT, args.dist)
    for name, line, kind in hits:
        print(f"{name}:{line}: {kind}")
    print(f"dist-pii: {len(hits)} PII-shaped strings in {args.dist}")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
