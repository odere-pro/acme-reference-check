import re
import shutil
from pathlib import Path

import pytest
from evaltask.stamp import code_hash

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
RESULTS = ROOT / "eval" / "RESULTS.md"
HASH_LINE = re.compile(r"^- Code hash: ([0-9a-f]{64})\.$", re.MULTILINE)


@pytest.mark.req("R-M11")
@pytest.mark.eval
def test_results_measured_the_current_code() -> None:
    found = HASH_LINE.findall(RESULTS.read_text(encoding="utf-8"))
    assert len(found) == 1, "eval/RESULTS.md has no Code hash line"
    assert found[0] == code_hash(ROOT)


@pytest.mark.req("R-M11")
def test_one_changed_byte_in_the_code_changes_the_hash(tmp_path: Path) -> None:
    shutil.copytree(ROOT / "src", tmp_path / "src", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(ROOT / "models.yaml", tmp_path / "models.yaml")
    before = code_hash(tmp_path)
    quotes = tmp_path / "src" / "validate" / "quotes.py"
    quotes.write_bytes(quotes.read_bytes() + b" ")
    assert code_hash(tmp_path) != before


@pytest.mark.req("R-M11")
def test_a_changed_test_file_keeps_the_hash(tmp_path: Path) -> None:
    shutil.copytree(ROOT / "src", tmp_path / "src", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(ROOT / "models.yaml", tmp_path / "models.yaml")
    before = code_hash(tmp_path)
    test = tmp_path / "src" / "validate" / "tests" / "test_validate.py"
    test.write_bytes(test.read_bytes() + b" ")
    assert code_hash(tmp_path) == before


@pytest.mark.req("R-M11")
def test_a_changed_todo_file_keeps_the_hash_and_a_prompt_changes_it(tmp_path: Path) -> None:
    shutil.copytree(ROOT / "src", tmp_path / "src", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(ROOT / "models.yaml", tmp_path / "models.yaml")
    before = code_hash(tmp_path)
    todo = tmp_path / "src" / "validate" / "TODO.md"
    todo.write_bytes(todo.read_bytes() + b" ")
    assert code_hash(tmp_path) == before
    prompt = next((tmp_path / "src" / "extract" / "prompts").glob("*.md"))
    prompt.write_bytes(prompt.read_bytes() + b" ")
    assert code_hash(tmp_path) != before


@pytest.mark.req("R-M11")
@pytest.mark.parametrize("entry", ["src/cli/main.py", "src/pipeline/trail.py"])
def test_a_changed_entry_point_keeps_the_hash(tmp_path: Path, entry: str) -> None:
    shutil.copytree(ROOT / "src", tmp_path / "src", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(ROOT / "models.yaml", tmp_path / "models.yaml")
    before = code_hash(tmp_path)
    path = tmp_path / entry
    path.write_bytes(path.read_bytes() + b" ")
    new = tmp_path / "src" / "api" / "app.py"
    new.parent.mkdir(exist_ok=True)
    new.write_text("VALUE = 1\n", encoding="utf-8")
    assert code_hash(tmp_path) == before


@pytest.mark.req("R-M11")
@pytest.mark.parametrize(
    "part", ["src/bundle/adapter.py", "src/gateway/clients.py", "src/rules/checklists/cardiology.yaml"]
)
def test_a_changed_part_of_the_check_changes_the_hash(tmp_path: Path, part: str) -> None:
    shutil.copytree(ROOT / "src", tmp_path / "src", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(ROOT / "models.yaml", tmp_path / "models.yaml")
    before = code_hash(tmp_path)
    path = tmp_path / part
    path.write_bytes(path.read_bytes() + b" ")
    assert code_hash(tmp_path) != before
