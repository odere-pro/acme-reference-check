from pathlib import Path

import pytest
import trace_musts

pytestmark = pytest.mark.req("B-M34")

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


BRIEF = """# Brief

| ID | Requirement |
|---|---|
| B-M5 | Show how the work was done |
"""

CARD_MARK = """import pytest


@pytest.mark.req("R-M1")
def test_one() -> None:
    assert True


@pytest.mark.req("B-M5")
def test_brief() -> None:
    assert True


@pytest.mark.req("S1-lint")
def test_card() -> None:
    assert True
"""


def test_a_mark_that_no_spec_file_defines_is_listed_and_exits_1(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = tree(tmp_path, {"test_one.py": CARD_MARK, "test_two.py": MODULE_MARK})
    (root / "brief.md").write_text(BRIEF, encoding="utf-8")
    code = trace_musts.main(["--spec", str(root / "spec.md"), "--brief", str(root / "brief.md"), "--root", str(root)])
    out = capsys.readouterr().out
    assert code == 1
    assert "trace: S1-lint is not defined in a spec file: src/feat/tests/test_one.py::test_card" in out
    assert "B-M5 is not defined" not in out
    assert "trace: 1 mark with no ID in a spec file" in out


def test_marks_with_spec_and_brief_ids_pass(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = tree(tmp_path, {"test_one.py": CARD_MARK.replace('"S1-lint"', '"R-S1"'), "test_two.py": MODULE_MARK})
    (root / "brief.md").write_text(BRIEF, encoding="utf-8")
    code = trace_musts.main(["--spec", str(root / "spec.md"), "--brief", str(root / "brief.md"), "--root", str(root)])
    assert code == 0
    assert "not defined" not in capsys.readouterr().out


def test_each_mark_of_the_repo_has_an_id_in_a_spec_file() -> None:
    root = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
    spec = root / "spec" / "02-compiled-spec.md"
    assert trace_musts.unknown_marks([spec, root / "spec" / "01-requirements.md"], root) == []


@pytest.mark.parametrize(
    ("line", "report"),
    [
        ("", "trace: intent signed off for 0 of 2 Musts; not signed off: R-M1, R-M2"),
        ("- **Intent signed off:** none.\n", "trace: intent signed off for 0 of 2 Musts; not signed off: R-M1, R-M2"),
        (
            "- **Intent signed off:** R-M2, by the owner on 2026-12-15.\n",
            "trace: intent signed off for 1 of 2 Musts; not signed off: R-M1",
        ),
        ("- **Intent signed off:** R-M1, R-M2, by the owner.\n", "trace: intent signed off for 2 of 2 Musts"),
    ],
)
def test_trace_reports_the_intent_sign_off_of_the_musts(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], line: str, report: str
) -> None:
    root = tree(tmp_path, {"test_one.py": MARKED, "test_two.py": MODULE_MARK})
    (root / "spec.md").write_text(SPEC + line, encoding="utf-8")
    code = trace_musts.main(["--spec", str(root / "spec.md"), "--brief", str(root / "spec.md"), "--root", str(root)])
    assert code == 0
    assert capsys.readouterr().out.splitlines()[-1] == report
