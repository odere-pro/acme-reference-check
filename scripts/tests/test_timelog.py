import json
from datetime import UTC, datetime
from pathlib import Path

import pytest
import timelog

pytestmark = pytest.mark.req("S4-time")

NOW = datetime(2026, 12, 8, 16, 30, 0, tzinfo=UTC)

TABLE = (
    "# Timetable\n\n"
    "## Stages\n\n"
    "| Stage | Name | Planned (min) | Start | End | Measured (min) |\n"
    "|---|---|---:|---|---|---:|\n"
    "| 1 | Brief to requirements | 15 | | | |\n"
    "| 4 | Repo, harness, CI | 20 | | | |\n"
    "| 10 | Log, hours, release | 15 | | | |\n\n"
    "## Totals\n\nText.\n"
)


def project(tmp_path: Path, table: str = TABLE, log: str | None = None) -> Path:
    (tmp_path / "docs" / "history").mkdir(parents=True)
    (tmp_path / "docs" / "history" / "timetable.md").write_text(table, encoding="utf-8")
    if log is not None:
        (tmp_path / "docs" / "history" / "work-log.jsonl").write_text(log, encoding="utf-8")
    return tmp_path


def run(root: Path, capsys: pytest.CaptureFixture[str], *args: str, now: datetime = NOW) -> dict[str, object]:
    code = timelog.main([*args, "--root", str(root)], now=now)
    assert code == 0
    out = capsys.readouterr().out.strip().splitlines()
    assert len(out) == 1
    result = json.loads(out[0])
    assert isinstance(result, dict)
    return result


def log_rows(root: Path) -> list[str]:
    text = (root / "docs" / "history" / "timetable.md").read_text(encoding="utf-8")
    section = text.split(timelog.LOG_HEADING, 1)[1]
    return [line for line in section.splitlines() if line.startswith("| 20")]


def stage_row(root: Path, stage: int) -> list[str]:
    for line in (root / "docs" / "history" / "timetable.md").read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells[0] == str(stage):
            return cells
    raise AssertionError(f"no row for stage {stage}")


def test_stage_start_prints_utc_timestamp_and_null_clock_before_worklog_start(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = project(tmp_path)
    result = run(root, capsys, "stage-start", "--stage", "4")
    assert result == {"event": "stage-start", "id": "4", "timestamp": "2026-12-08T16:30:00Z", "clock_minutes": None}


def test_clock_minutes_count_from_the_last_worklog_start(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    log = (
        '{"kind": "start", "ts": "2026-12-08T14:00:00+00:00"}\n'
        '{"kind": "activity", "ts": "2026-12-08T15:00:00+00:00"}\n'
        '{"kind": "start", "ts": "2026-12-08T16:00:00+00:00"}\n'
    )
    root = project(tmp_path, log=log)
    result = run(root, capsys, "card-end", "--card", "S4-time")
    assert result["clock_minutes"] == 30


def test_empty_log_file_gives_null_clock(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = project(tmp_path, log="")
    assert run(root, capsys, "card-end", "--card", "S4-ci")["clock_minutes"] is None


def test_each_call_adds_one_log_row(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = project(tmp_path)
    run(root, capsys, "stage-start", "--stage", "4")
    run(root, capsys, "card-end", "--card", "S4-repo", now=datetime(2026, 12, 8, 16, 40, tzinfo=UTC))
    assert log_rows(root) == [
        "| 2026-12-08T16:30:00Z | stage-start | 4 | |",
        "| 2026-12-08T16:40:00Z | card-end | S4-repo | |",
    ]


def test_log_section_is_created_in_a_table_with_no_log(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = project(tmp_path, table="# Timetable\n")
    run(root, capsys, "card-end", "--card", "S4-ci")
    text = (root / "docs" / "history" / "timetable.md").read_text(encoding="utf-8")
    assert text.startswith("# Timetable\n")
    assert timelog.LOG_HEADING in text
    assert len(log_rows(root)) == 1


def test_missing_timetable_is_created(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    run(tmp_path, capsys, "stage-end", "--stage", "4")
    assert len(log_rows(tmp_path)) == 1


def test_stage_start_and_end_fill_the_stage_row(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = project(tmp_path)
    run(root, capsys, "stage-start", "--stage", "4")
    run(root, capsys, "stage-end", "--stage", "4", now=datetime(2026, 12, 8, 16, 52, 40, tzinfo=UTC))
    assert stage_row(root, 4) == [
        "4",
        "Repo, harness, CI",
        "20",
        "2026-12-08T16:30:00Z",
        "2026-12-08T16:52:40Z",
        "22.7",
    ]
    assert stage_row(root, 1) == ["1", "Brief to requirements", "15", "", "", ""]


def test_stage_end_with_no_start_leaves_measured_empty(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = project(tmp_path)
    result = run(root, capsys, "stage-end", "--stage", "10")
    assert result["timestamp"] == "2026-12-08T16:30:00Z"
    assert stage_row(root, 10) == ["10", "Log, hours, release", "15", "", "2026-12-08T16:30:00Z", ""]
    assert log_rows(root) == ["| 2026-12-08T16:30:00Z | stage-end | 10 | |"]


def test_stage_without_a_row_still_logs(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = project(tmp_path)
    run(root, capsys, "stage-start", "--stage", "7")
    assert log_rows(root) == ["| 2026-12-08T16:30:00Z | stage-start | 7 | |"]


def test_clock_minutes_go_into_the_log_row(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = project(tmp_path, log='{"kind": "start", "ts": "2026-12-08T16:00:00+00:00"}\n')
    run(root, capsys, "stage-end", "--stage", "4")
    assert log_rows(root) == ["| 2026-12-08T16:30:00Z | stage-end | 4 | 30 |"]


def test_import_progress_copies_the_stage_times(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = project(tmp_path)
    state = {"timings": {"1": {"start": "2026-12-08T15:01:42Z", "end": "2026-12-08T15:09:41Z", "minutes": None}}}
    progress = tmp_path / "PROGRESS.md"
    progress.write_text("# PROGRESS\n\n## State\n\n```json\n" + json.dumps(state) + "\n```\n", encoding="utf-8")
    code = timelog.main(["import-progress", "--progress", str(progress), "--root", str(root)], now=NOW)
    assert code == 0
    assert stage_row(root, 1) == [
        "1",
        "Brief to requirements",
        "15",
        "2026-12-08T15:01:42Z",
        "2026-12-08T15:09:41Z",
        "8.0",
    ]
    assert "stages 1" in capsys.readouterr().out


def test_import_progress_without_state_exits_2(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = project(tmp_path)
    progress = tmp_path / "PROGRESS.md"
    progress.write_text("# PROGRESS\n", encoding="utf-8")
    assert timelog.main(["import-progress", "--progress", str(progress), "--root", str(root)], now=NOW) == 2
    assert "no State block" in capsys.readouterr().err


def test_bad_worklog_line_is_skipped(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = project(tmp_path, log='not json\n{"kind": "start", "ts": "2026-12-08T16:20:00+00:00"}\n')
    assert run(root, capsys, "card-end", "--card", "S4-ci")["clock_minutes"] == 10


def test_naive_clock_is_refused() -> None:
    with pytest.raises(ValueError, match="UTC"):
        timelog.stamp(datetime(2026, 12, 8, 16, 30))
