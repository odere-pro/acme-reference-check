"""Fill the missing minutes of the AI work log from the clock, never from a guess.

The end of a card is its card-end event in the timetable log, or else the time of its merge commit. The start of a card
is the end of the card before it, or the last stage start, whichever is later.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
EVENT = re.compile(r"^\| (\S+Z) \| (stage-start|card-end) \| (\S+) \|", re.M)
MERGED = re.compile(r"^- (S\d+-[\w-]+) merged: (.+)$", re.M)
CARD = re.compile(r"^(S\d+-[\w-]+):")


def when(text: str) -> datetime:
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def card_ends(timetable: str, merges: dict[str, datetime]) -> list[tuple[str, datetime]]:
    ends = {card: when(t) for t, event, card in EVENT.findall(timetable) if event == "card-end"}
    return sorted({**merges, **ends}.items(), key=lambda item: item[1])


def card_minutes(timetable: str, merges: dict[str, datetime]) -> dict[str, int]:
    starts = sorted(when(t) for t, event, _ in EVENT.findall(timetable) if event == "stage-start")
    out: dict[str, int] = {}
    previous: datetime | None = None
    for card, end in card_ends(timetable, merges):
        begins = [s for s in starts if s <= end]
        if not begins:
            continue
        start = max(begins[-1], previous) if previous else begins[-1]
        out[card] = round((end - start).total_seconds() / 60)
        previous = end
    return out


def merge_times(stages: str, log: str) -> dict[str, datetime]:
    times: dict[str, datetime] = {}
    for line in log.splitlines():
        stamp, _, subject = line.partition(" ")
        times.setdefault(subject, datetime.fromisoformat(stamp))
    return {card: times[subject] for card, subject in MERGED.findall(stages) if subject in times}


def fill(rows: list[dict[str, object]], minutes: dict[str, int]) -> list[dict[str, object]]:
    out = []
    for row in rows:
        found = CARD.match(str(row.get("task", "")))
        if row.get("kind") == "row" and row.get("minutes") is None and found and found.group(1) in minutes:
            row = {**row, "minutes": minutes[found.group(1)]}
        out.append(row)
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Fill the missing work-log minutes from the clock.")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args(argv)
    history = ROOT / "docs" / "history"
    git = ["git", "-C", str(ROOT), "log", "--format=%cI %s", "main"]
    log = subprocess.run(git, check=True, capture_output=True, text=True).stdout
    merges = merge_times((history / "stages.md").read_text(encoding="utf-8"), log)
    minutes = card_minutes((history / "timetable.md").read_text(encoding="utf-8"), merges)
    path = history / "work-log.jsonl"
    rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    filled = fill(rows, minutes)
    for old, new in zip(rows, filled, strict=True):
        if old.get("minutes") != new.get("minutes"):
            print(f"{str(new['task']).split(':')[0]}: {new['minutes']} min")
    if args.write:
        path.write_text(
            "".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n" for r in filled), encoding="utf-8"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
