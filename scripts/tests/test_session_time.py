import json
from pathlib import Path

import pytest
import session_time

pytestmark = pytest.mark.req("S10-log")


def t(minute: int) -> str:
    return f"2026-12-08T10:{minute:02d}:00Z"


def prompt(minute: int) -> dict[str, object]:
    return {"type": "user", "timestamp": t(minute), "message": {"content": "do it"}}


def reply(minute: int) -> dict[str, object]:
    return {"type": "assistant", "timestamp": t(minute), "message": {"content": []}}


def tool_result(minute: int) -> dict[str, object]:
    return {"type": "user", "timestamp": t(minute), "message": {"content": [{"type": "tool_result"}]}}


def meta(minute: int) -> dict[str, object]:
    return {"type": "last-prompt", "timestamp": t(minute)}


def write(path: Path, events: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(e) for e in events) + "\n", encoding="utf-8")


@pytest.fixture
def logs(tmp_path: Path) -> Path:
    write(tmp_path / "s1.jsonl", [prompt(0), tool_result(5), reply(10), meta(39), prompt(40), reply(45)])
    write(tmp_path / "s1" / "subagents" / "a.jsonl", [reply(43), reply(55)])
    write(tmp_path / "s1" / "subagents" / "journal.jsonl", [reply(0), reply(59)])
    return tmp_path


def test_outcome_active_total_skips_the_wait_and_counts_overlap_once(
    logs: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert session_time.main(["--logs", str(logs)]) == 0
    out = capsys.readouterr().out
    assert "main turns: 15.0 min" in out
    assert "agents: 12.0 min (1 agent logs)" in out
    assert "active total: 25.0 min" in out
    assert "wall clock: 55.0 min" in out


def test_split_gives_active_minutes_before_and_after(logs: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert session_time.main(["--logs", str(logs), "--split", "2026-12-08T10:30:00Z"]) == 0
    out = capsys.readouterr().out
    assert "active from 2026-12-08T10:00+00:00: 10.0 min" in out
    assert "active from 2026-12-08T10:30+00:00: 15.0 min" in out


def test_empty_folder_exits_2(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert session_time.main(["--logs", str(tmp_path)]) == 2
    assert "no session log" in capsys.readouterr().err


def test_bad_line_is_skipped(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (tmp_path / "s.jsonl").write_text(
        "not json\n" + json.dumps(prompt(0)) + "\n" + json.dumps(reply(2)) + "\n", encoding="utf-8"
    )
    assert session_time.main(["--logs", str(tmp_path)]) == 0
    assert "active total: 2.0 min" in capsys.readouterr().out


def test_a_log_without_a_turn_of_a_person_counts_no_turn() -> None:
    events = [{"type": "assistant", "timestamp": "2026-12-08T10:00:00Z"}]
    assert session_time.turns(events) == []


def test_gap_cap_leaves_out_each_long_gap_and_joins_more_folders(
    logs: Path, tmp_path_factory: pytest.TempPathFactory, capsys: pytest.CaptureFixture[str]
) -> None:
    other = tmp_path_factory.mktemp("other")
    write(other / "s2.jsonl", [prompt(50), reply(52)])
    assert session_time.main(["--logs", str(logs), "--logs", str(other), "--gap-cap", "5"]) == 0
    out = capsys.readouterr().out
    assert "active with gaps over 5 min left out: 25.0 min" in out
