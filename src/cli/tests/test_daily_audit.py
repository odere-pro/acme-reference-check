import json
from pathlib import Path

import pytest

from cli import main
from cli.tests.test_cli import ROOT, SYNTHETIC, FakeFactory
from kernel.fakes import FixedClock

pytestmark = pytest.mark.req("R-M10")


def test_the_cli_without_an_audit_path_writes_the_file_of_the_day(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    env = {"AUDIT_HMAC_KEY": "test-key-not-a-secret", "AUDIT_HMAC_KEY_ID": "k-test"}
    argv = ["check", str(SYNTHETIC / "bundle-01.json"), "--models", str(ROOT / "models.yaml")]
    argv += ["--checklist", str(ROOT / "src" / "rules" / "checklists" / "cardiology.yaml")]
    code = main(argv, factory=FakeFactory(), out=lambda text: None, env=env, clock=FixedClock())
    assert code == 0
    assert sorted(path.name for path in (tmp_path / "out").iterdir()) == ["audit-2026-12-01.jsonl"]
    line = json.loads((tmp_path / "out" / "audit-2026-12-01.jsonl").read_text(encoding="utf-8"))
    assert line["ts"].startswith("2026-12-01")


@pytest.mark.req("R-M8")
def test_outcome_the_cli_finds_the_models_file_from_any_folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    env = {"AUDIT_HMAC_KEY": "test-key-not-a-secret", "AUDIT_HMAC_KEY_ID": "k-test"}
    printed: list[str] = []
    argv = ["check", str(SYNTHETIC / "bundle-01.json"), "--audit", str(tmp_path / "audit.jsonl")]
    code = main(argv, factory=FakeFactory(), out=printed.append, env=env, clock=FixedClock())
    assert code == 0
    assert json.loads(printed[-1])["findings"]
