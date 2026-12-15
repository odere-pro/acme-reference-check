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


SVG_TEXT = re.compile(r"<text[^>]*>([^<]*)</text>")


def section(text: str, heading: str) -> str:
    start = text.index(f"\n## {heading}\n")
    end = text.find("\n## ", start + 1)
    return text[start : end if end > 0 else len(text)]


def table_rows(text: str) -> list[list[str]]:
    lines = [line for line in text.splitlines() if line.startswith("| ")]
    return [[c.strip() for c in line.strip("|").split(" | ")] for line in lines[1:]]


def diagram_problems(text: str, diagrams: Path) -> list[str]:
    mapped = [row[0] for row in table_rows(section(text, "Pattern map"))]
    shown = table_rows(section(text, "Patterns on the diagrams"))
    problems = [f"{p}: no diagram row" for p in mapped if p not in [row[0] for row in shown]]
    for pattern, diagram, label, *_ in shown:
        svg = diagrams / f"{diagram.strip('`')}.svg"
        labels = [t.strip() for t in SVG_TEXT.findall(svg.read_text(encoding="utf-8"))] if svg.is_file() else []
        if label.strip('"') not in labels:
            problems.append(f"{pattern}: {label} is not on {diagram}")
    return problems


def test_each_pattern_has_a_label_on_a_diagram() -> None:
    assert diagram_problems(PATTERNS_DOC.read_text(encoding="utf-8"), PATTERNS_DOC.parent / "diagrams") == []


def test_the_diagram_gate_finds_a_missing_row_and_a_wrong_label(tmp_path: Path) -> None:
    (tmp_path / "d.svg").write_text("<svg><text x='1'>Door</text></svg>", encoding="utf-8")
    text = (
        "\n## Pattern map\n\n| Pattern | Code |\n|---|---|\n| A | x |\n| B | y |\n"
        "\n## Patterns on the diagrams\n\n| Pattern | Diagram | Label | Use |\n|---|---|---|---|\n"
        '| A | `d` | "Gate" | z |\n'
    )
    assert diagram_problems(text, tmp_path) == ["B: no diagram row", 'A: "Gate" is not on `d`']


def test_each_pattern_of_the_map_tells_why_it_was_chosen() -> None:
    part = section(PATTERNS_DOC.read_text(encoding="utf-8"), "Pattern map")
    header = next(line for line in part.splitlines() if line.startswith("| Pattern |"))
    assert header == "| Pattern | Why | Code | Decision | Gate |"
    rows = table_rows(part)
    assert len(rows) == 14
    assert [row[0] for row in rows if len(row) != 5 or len(row[1].split()) < 6] == []
