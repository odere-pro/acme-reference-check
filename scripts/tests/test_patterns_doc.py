import ast
import re
from pathlib import Path

import pytest

pytestmark = pytest.mark.req("B-M40")

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
PATTERNS_DOC = ROOT / "docs" / "patterns.md"
CODE_REF = re.compile(r"`([\w.-]+/[\w./-]+\.(?:py|toml|yaml|md)|[\w.-]+\.(?:toml|yaml))(?:::([\w.]+))?`")
FOLDER_REF = re.compile(r"`(src/[\w]+/)`")
IMAGE_REF = re.compile(r"\]\((diagrams/[\w-]+\.svg)\)")


def _top_names(tree: ast.Module) -> dict[str, ast.AST]:
    names: dict[str, ast.AST] = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef):
            names[node.name] = node
        targets = (
            node.targets if isinstance(node, ast.Assign) else [node.target] if isinstance(node, ast.AnnAssign) else []
        )
        names.update({t.id: node for t in targets if isinstance(t, ast.Name)})
    return names


def _has_name(path: Path, dotted: str) -> bool:
    head, *rest = dotted.split(".")
    node = _top_names(ast.parse(path.read_text(encoding="utf-8"))).get(head)
    if node is None or not rest:
        return node is not None
    members = node.body if isinstance(node, ast.ClassDef) else []
    return any(getattr(m, "name", None) == rest[0] for m in members)


def broken_refs(text: str, root: Path, doc_dir: Path) -> list[str]:
    broken = [f for f in FOLDER_REF.findall(text) if not (root / f).is_dir()]
    broken += [i for i in IMAGE_REF.findall(text) if not (doc_dir / i).is_file()]
    for path, name in CODE_REF.findall(text):
        found = root / path
        if not found.is_file():
            broken.append(path)
        elif name and not _has_name(found, name):
            broken.append(f"{path}::{name}")
    return broken


def test_each_code_reference_of_the_patterns_doc_exists() -> None:
    text = PATTERNS_DOC.read_text(encoding="utf-8")
    assert len(CODE_REF.findall(text)) >= 14
    assert broken_refs(text, ROOT, PATTERNS_DOC.parent) == []


def test_the_reference_gate_finds_each_broken_form(tmp_path: Path) -> None:
    (tmp_path / "src" / "a").mkdir(parents=True)
    (tmp_path / "src" / "a" / "m.py").write_text("class K:\n    def run(self): ...\nX = 1\n", encoding="utf-8")
    text = (
        "`src/a/m.py::K.run` `src/a/m.py::X` `src/a/` "
        "`src/a/m.py::K.gone` `src/a/m.py::Y` `src/a/none.py` `src/b/` ![d](diagrams/none.svg) `none.yaml` `m.py`"
    )
    assert broken_refs(text, tmp_path, tmp_path) == [
        "src/b/",
        "diagrams/none.svg",
        "src/a/m.py::K.gone",
        "src/a/m.py::Y",
        "src/a/none.py",
        "none.yaml",
    ]
