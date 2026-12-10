from __future__ import annotations

import argparse
import io
import re
import subprocess
import sys
import zipfile
from pathlib import Path

from build_site import build

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
EXCLUDED = (".env", "out/", ".claude/worktrees/")
REF = re.compile(r"^[\w][\w./-]*$")


def tracked_zip(ref: str, root: Path) -> bytes:
    if not REF.match(ref):
        raise ValueError("the ref must be a branch, a tag or a commit name")
    done = subprocess.run(["git", "archive", "--format=zip", ref], cwd=root, capture_output=True, check=True)
    return done.stdout


def is_excluded(name: str) -> bool:
    return any(name == part.rstrip("/") or name.startswith(part) or f"/{part}" in f"/{name}" for part in EXCLUDED)


def bundle(ref: str, out: Path, root: Path = ROOT) -> list[str]:
    site = root / "site"
    build(site)
    pages = sorted(p for p in site.rglob("*") if p.is_file())
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(tracked_zip(ref, root))) as source, zipfile.ZipFile(out, "w") as target:
        for item in source.infolist():
            if not is_excluded(item.filename):
                target.writestr(item, source.read(item))
        names = set(target.namelist())
        for page in pages:
            name = page.relative_to(root).as_posix()
            if name not in names:
                target.write(page, name)
        return sorted(target.namelist())


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Zip the repo at a ref with the built site, for use offline.")
    parser.add_argument("--ref", default="HEAD")
    parser.add_argument("--out", type=Path, default=ROOT / "out" / "bundle.zip")
    args = parser.parse_args(argv)
    names = bundle(args.ref, args.out)
    print(f"bundle: {len(names)} files in {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
