import json
from collections.abc import Sequence
from pathlib import Path

import pytest
import verify_run

pytestmark = pytest.mark.req("R-S7")

SUBSET = {"full": False, "python": ["src/validate/tests"], "vitest": False, "e2e": []}


def write(tmp_path: Path, plan: object) -> Path:
    path = tmp_path / "plan.json"
    path.write_text(json.dumps(plan), encoding="utf-8")
    return path


def test_missing_or_broken_plan_reads_as_none(tmp_path: Path) -> None:
    assert verify_run.read_plan(tmp_path / "absent.json") is None
    (tmp_path / "bad.json").write_text("{", encoding="utf-8")
    assert verify_run.read_plan(tmp_path / "bad.json") is None
    assert verify_run.read_plan(write(tmp_path, [1])) is None
    assert verify_run.read_plan(write(tmp_path, SUBSET)) == SUBSET


@pytest.mark.parametrize(
    ("plan", "expected"),
    [
        (None, "full"),
        ({"full": True, "python": ["a"]}, "full"),
        ({"full": False, "python": "a"}, "full"),
        ({"full": False, "python": [""]}, "full"),
        ({"full": False, "python": []}, "none"),
        ({"full": False, "python": ["a/tests", "b/test_x.py"]}, "a/tests b/test_x.py"),
    ],
)
def test_python_selection(plan: dict[str, object] | None, expected: str) -> None:
    assert verify_run.python_selection(plan) == expected


@pytest.mark.parametrize(
    ("plan", "expected"),
    [
        (None, "full"),
        ({"full": True}, "full"),
        ({"full": False, "vitest": False}, "skip"),
        ({"full": False, "vitest": True}, "all"),
        ({"full": False, "vitest": True, "reasons": ["x"]}, "all"),
        ({"full": False, "vitest": True, "reasons": [{"path": "docs/a.md", "selects": ["vitest"]}]}, "all"),
        ({"full": False, "vitest": True, "reasons": [{"path": "web/src/a.ts", "selects": ["vitest"]}]}, "changed"),
    ],
)
def test_vitest_selection(plan: dict[str, object] | None, expected: str) -> None:
    assert verify_run.vitest_selection(plan) == expected


def test_why_classifies_one_file(tmp_path: Path) -> None:
    (tmp_path / "devkit.toml").write_text(
        '[select]\nfull = ["Makefile"]\nrules = [{ glob = "docs/**", vitest = true }]\n', encoding="utf-8"
    )
    (tmp_path / "scripts").mkdir()
    rows = verify_run.why(str(tmp_path / "docs" / "a.md"), "origin/main", tmp_path, lambda module: set())
    assert rows == [{"path": "docs/a.md", "rule": "table docs/**", "selects": ["vitest"]}]
    rows = verify_run.why(str(tmp_path / "Makefile"), "origin/main", tmp_path, lambda module: set())
    assert rows[0]["selects"] == ["full"]


class Fake:
    def __init__(self, plan_path: Path, plan: object, fail: set[str]) -> None:
        self.plan_path, self.plan, self.fail = plan_path, plan, fail
        self.calls: list[list[str]] = []
        self.now = 0.0

    def run(self, command: Sequence[str]) -> int:
        self.calls.append(list(command))
        if command[2] == "plan":
            self.plan_path.write_text(json.dumps(self.plan), encoding="utf-8")
        return 1 if command[2] in self.fail else 0

    def clock(self) -> float:
        self.now += 0.5
        return self.now


def test_run_steps_skips_e2e_when_none_selected(tmp_path: Path) -> None:
    fake = Fake(tmp_path / "plan.json", SUBSET, {"docs"})
    rows = verify_run.run_steps("origin/main", False, fake.run, fake.clock, fake.plan_path, True)
    names = [name for name, _, _ in rows]
    assert names == ["plan", *verify_run.LINTS, "test-changed", "web-test-changed", "web-e2e-changed"]
    assert dict((n, r) for n, _, r in rows)["docs"] == "FAIL"
    assert rows[-1] == ("web-e2e-changed", 0.0, "SKIP")
    assert fake.calls[0] == ["make", "--no-print-directory", "plan", "BASE=origin/main"]
    assert all(seconds == 0.5 for _, seconds, result in rows if result != "SKIP")


def test_run_steps_runs_e2e_when_selected_and_installed(tmp_path: Path) -> None:
    plan = {**SUBSET, "e2e": ["@page:home"]}
    fake = Fake(tmp_path / "plan.json", plan, set())
    rows = verify_run.run_steps("main", True, fake.run, fake.clock, fake.plan_path, True)
    assert rows[-1][0] == "web-e2e-changed" and rows[-1][2] == "PASS"
    assert fake.calls[0][-1] == "FULL=1"
    fake = Fake(tmp_path / "plan.json", plan, set())
    rows = verify_run.run_steps("main", False, fake.run, fake.clock, fake.plan_path, False)
    assert rows[-1][2] == "SKIP"


def test_table_reports_each_step_and_the_total() -> None:
    text = verify_run.table([("lint", 1.25, "PASS"), ("docs", 2.0, "FAIL"), ("web-e2e-changed", 0.0, "SKIP")])
    lines = text.splitlines()
    assert lines[0].split() == ["verify:", "step", "seconds", "result"]
    assert lines[2].split() == ["verify:", "docs", "2.0", "FAIL"]
    assert lines[-1].split() == ["verify:", "total", "3.2", "FAIL", "(1", "failed)"]


def test_main_prints_the_selections(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(verify_run, "PLAN", write(tmp_path, SUBSET))
    assert verify_run.main(["python"]) == 0
    assert verify_run.main(["vitest"]) == 0
    assert capsys.readouterr().out.split() == ["src/validate/tests", "skip"]


def test_main_why_and_run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setattr(verify_run, "why", lambda file, base: [{"path": file, "rule": "r", "selects": []}])
    assert verify_run.main(["why", "x.md"]) == 0
    assert "why: x.md [r] -> no test" in capsys.readouterr().out
    monkeypatch.setattr(verify_run, "run_steps", lambda *args: [("lint", 1.0, "FAIL")])
    assert verify_run.main(["run"]) == 1
    assert "FAIL (1 failed)" in capsys.readouterr().out
