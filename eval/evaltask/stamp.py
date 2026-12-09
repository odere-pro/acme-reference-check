from __future__ import annotations

import hashlib
import os
from pathlib import Path

SKIP_PARTS = frozenset({"tests", "__pycache__"})
SUFFIXES = frozenset({".py", ".md", ".yaml"})


def _kept(path: Path, root: Path) -> bool:
    parts = set(path.relative_to(root).parts)
    if not path.is_file() or path.suffix not in SUFFIXES or SKIP_PARTS & parts:
        return False
    return path.suffix != ".md" or "prompts" in parts


def _files(root: Path) -> list[Path]:
    found = [p for p in (root / "src").rglob("*") if _kept(p, root)]
    return sorted([*found, root / "models.yaml"])


def code_hash(root: Path) -> str:
    """The hash covers the product code, the prompt and models.yaml, not the tests."""
    digest = hashlib.sha256()
    for path in _files(root):
        digest.update(path.relative_to(root).as_posix().encode())
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def commit() -> str:
    return os.environ.get("EVAL_COMMIT") or "unknown"


def stamp_lines(root: Path) -> list[str]:
    return [f"Commit: {commit()}.", f"Code hash: {code_hash(root)}."]
