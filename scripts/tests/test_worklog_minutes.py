import json
from datetime import datetime
from pathlib import Path

import pytest
from worklog_minutes import card_minutes, fill, merge_times

pytestmark = pytest.mark.req("B-M43")

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
HISTORY = ROOT / "docs" / "history"
TIMETABLE = """| 2026-12-08T10:00:00Z | stage-start | 6 | 0 |
| 2026-12-08T10:03:00Z | card-end | S6-a | 3 |
| 2026-12-08T10:05:30Z | card-end | S6-b | 5 |
| 2026-12-08T14:00:00Z | stage-start | 6 | 240 |
| 2026-12-08T14:04:00Z | card-end | S6-c | 244 |
| 2026-12-08T15:00:00Z | stage-start | 9 | 300 |
"""


def at(text: str) -> datetime:
    return datetime.fromisoformat(text)


def test_a_card_starts_at_the_end_of_the_card_before_it() -> None:
    assert card_minutes(TIMETABLE, {}) == {"S6-a": 3, "S6-b": 2, "S6-c": 4}


def test_a_card_after_a_restart_starts_at_the_new_stage_start() -> None:
    assert card_minutes(TIMETABLE, {})["S6-c"] == 4


def test_a_card_without_an_event_ends_at_its_merge_commit() -> None:
    merges = {"S9-x": at("2026-12-08T15:06:00+00:00"), "S9-y": at("2026-12-08T15:10:00+00:00")}
    found = card_minutes(TIMETABLE, merges)
    assert (found["S9-x"], found["S9-y"]) == (6, 4)


def test_the_card_event_wins_over_the_merge_commit() -> None:
    assert card_minutes(TIMETABLE, {"S6-a": at("2026-12-08T11:00:00+00:00")})["S6-a"] == 3


def test_the_merge_time_comes_from_the_subject_of_the_card() -> None:
    stages = "- S9-x merged: docs: add x\n- S9-z merged: docs: never merged\n"
    log = "2026-12-08T16:06:00+01:00 docs: add x\n2026-12-08T16:00:00+01:00 docs: add x\n"
    assert merge_times(stages, log) == {"S9-x": at("2026-12-08T16:06:00+01:00")}


def test_fill_keeps_a_logged_value_and_skips_a_row_without_a_card() -> None:
    rows: list[dict[str, object]] = [
        {"kind": "row", "task": "S6-a: one", "minutes": 9},
        {"kind": "row", "task": "S6-b: two"},
        {"kind": "row", "task": "ENGI-4: an AI error"},
        {"kind": "reflection"},
    ]
    filled = fill(rows, {"S6-a": 3, "S6-b": 2})
    assert [r.get("minutes") for r in filled] == [9, 2, None, None]
    assert "minutes" not in rows[1]


def test_the_clock_gives_the_minutes_that_were_logged_by_hand() -> None:
    timetable = (HISTORY / "timetable.md").read_text(encoding="utf-8")
    rows = [json.loads(line) for line in (HISTORY / "work-log.jsonl").read_text(encoding="utf-8").splitlines()]
    logged = {r["task"].split(":")[0]: r["minutes"] for r in rows[:7] if r.get("kind") == "row"}
    computed = card_minutes(timetable, {})
    assert logged == {card: computed[card] for card in logged}
