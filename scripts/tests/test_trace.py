from pathlib import Path

import pytest
import trace_musts

pytestmark = pytest.mark.req("S1-lint")

SPEC = """# Spec

## 5. Musts

| ID | Requirement | Pass test | Brief | Eval | Verify |
|---|---|---|---|---|---|
| R-M1 | Read a bundle | It loads | B-M6 | — | test |
| R-M2 | Load the checklist | It loads | B-M18 | — | test |

## 6. Extras

| R-S1 | Web page | `page` | B-S2 | test |
"""

MARKED = """import pytest


@pytest.mark.req("R-M1")
def test_one() -> None:
    assert True
"""

MODULE_MARK = """import pytest

pytestmark = [pytest.mark.req("R-M2")]


def test_two() -> None:
    assert True


class TestGroup:
    def test_three(self) -> None:
        assert True


def helper() -> None:
    return None
"""


def tree(tmp_path: Path, files: dict[str, str]) -> Path:
    (tmp_path / "spec.md").write_text(SPEC, encoding="utf-8")
    for name, text in files.items():
        path = tmp_path / "src" / "feat" / "tests" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return tmp_path


def test_a_must_without_a_test_is_listed_and_exits_1(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = tree(tmp_path, {"test_one.py": MARKED})
    code = trace_musts.main(["--spec", str(root / "spec.md"), "--root", str(root)])
    out = capsys.readouterr().out
    assert code == 1
    assert "R-M1: 1 test: src/feat/tests/test_one.py::test_one" in out
    assert "R-M2: no test" in out
    assert "R-S1" not in out
    assert "trace: 2 Musts, 1 with no test" in out


def test_a_module_mark_covers_each_test_of_the_module(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = tree(tmp_path, {"test_one.py": MARKED, "test_two.py": MODULE_MARK})
    code = trace_musts.main(["--spec", str(root / "spec.md"), "--root", str(root)])
    out = capsys.readouterr().out
    assert code == 0
    two = "src/feat/tests/test_two.py"
    assert f"R-M2: 2 tests: {two}::test_two, {two}::TestGroup::test_three" in out
    assert "trace: 2 Musts, 0 with no test" in out


def test_musts_reads_only_the_must_ids_of_the_spec() -> None:
    assert trace_musts.musts(SPEC) == ["R-M1", "R-M2"]


def test_the_repo_spec_has_a_test_for_each_must() -> None:
    root = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
    found = trace_musts.trace(root / "spec" / "02-compiled-spec.md", root)
    assert len(found) == 12
    assert all(found.values())
