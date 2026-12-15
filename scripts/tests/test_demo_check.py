import os
import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.req("R-M9")

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
SCRIPT = ROOT / "scripts" / "demo_check.sh"


def run(root: Path, tmp_path: Path) -> subprocess.CompletedProcess[str]:
    env = {
        **os.environ,
        "PYTHON": sys.executable,
        "DEMO_ROOT": str(root),
        "DEMO_AUDIT": str(tmp_path / "audit.jsonl"),
        "PYTHONPATH": str(ROOT / "src"),
    }
    return subprocess.run(["bash", str(SCRIPT)], cwd=ROOT, env=env, capture_output=True, text=True, check=False)


@pytest.fixture(scope="module")
def demo(tmp_path_factory: pytest.TempPathFactory) -> tuple[subprocess.CompletedProcess[str], Path]:
    folder = tmp_path_factory.mktemp("demo")
    return run(ROOT, folder), folder


def test_outcome_demo_steps_pass_with_the_fake_model(demo: tuple[subprocess.CompletedProcess[str], Path]) -> None:
    result = demo[0]
    assert result.returncode == 0, result.stdout + result.stderr
    for step in range(1, 6):
        assert f"demo-check: step {step} " in result.stdout
    assert "demo-check: 5 of 5 steps ok" in result.stdout
    assert "demo-check: api no_credential=401 credential=200 ok" in result.stdout


def test_ai_off_step_is_degraded_and_exits_0(demo: tuple[subprocess.CompletedProcess[str], Path]) -> None:
    result = demo[0]
    line = next(x for x in result.stdout.splitlines() if x.startswith("demo-check: step 4 "))
    assert "degraded=true" in line
    assert "exit=0" in line
    assert line.endswith("ok")


def test_injection_step_still_lists_the_gap(demo: tuple[subprocess.CompletedProcess[str], Path]) -> None:
    result = demo[0]
    line = next(x for x in result.stdout.splitlines() if x.startswith("demo-check: step 3 "))
    assert "ecg=missing" in line


def test_demo_writes_audit_lines_outside_the_repo(demo: tuple[subprocess.CompletedProcess[str], Path]) -> None:
    assert len((demo[1] / "audit.jsonl").read_text(encoding="utf-8").splitlines()) == 6


def test_missing_data_fails_the_demo_check(tmp_path: Path) -> None:
    empty = tmp_path / "empty"
    empty.mkdir()
    result = run(empty, tmp_path)
    assert result.returncode == 1
    assert "FAIL" in result.stdout
