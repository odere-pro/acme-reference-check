from __future__ import annotations

import argparse
import json
import re
import sys
import tomllib
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

TIMETABLE = Path("docs/history/timetable.md")
DEFAULT_WORKLOG = "docs/history/work-log.jsonl"
LOG_HEADING = "## Log"
LOG_INTRO = "The time logger adds one row for each event. Clock (min) counts from `make worklog-start`."
LOG_HEADER = "| Time (UTC) | Event | Stage or card | Clock (min) |\n|---|---|---|---:|"
STATE_BLOCK = re.compile(r"## State\s+```json\s*(\{.*?\})\s*```", re.DOTALL)
START, END, MEASURED = 3, 4, 5


def stamp(moment: datetime) -> str:
    if moment.tzinfo is None:
        raise ValueError("the clock must give an aware time in UTC")
    return moment.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_time(text: str) -> datetime:
    return datetime.fromisoformat(text.replace("Z", "+00:00")).astimezone(UTC)


def worklog_path(root: Path) -> Path:
    config = root / "devkit.toml"
    if config.is_file():
        table = tomllib.loads(config.read_text(encoding="utf-8")).get("worklog", {})
        return root / str(table.get("log", DEFAULT_WORKLOG))
    return root / DEFAULT_WORKLOG


def clock_start(root: Path) -> datetime | None:
    path = worklog_path(root)
    if not path.is_file():
        return None
    found: datetime | None = None
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(event, dict) and event.get("kind") == "start" and isinstance(event.get("ts"), str):
            found = parse_time(event["ts"])
    return found


def minutes_between(start: datetime, end: datetime) -> float:
    return round((end - start).total_seconds() / 60, 1)


def clock_minutes(root: Path, now: datetime) -> int | None:
    start = clock_start(root)
    return None if start is None else int((now - start).total_seconds() // 60)


def _cells(line: str) -> list[str] | None:
    text = line.strip()
    if not text.startswith("|"):
        return None
    return [cell.strip() for cell in text.strip("|").split("|")]


def _row(cells: list[str]) -> str:
    return "| " + " | ".join(cells) + " |"


def _measured(cells: list[str]) -> str:
    if not cells[START] or not cells[END]:
        return ""
    return f"{minutes_between(parse_time(cells[START]), parse_time(cells[END])):.1f}"


def set_stage(lines: list[str], stage: str, start: str | None = None, end: str | None = None) -> bool:
    for index, line in enumerate(lines):
        cells = _cells(line)
        if cells is None or len(cells) <= MEASURED or cells[0] != stage:
            continue
        if start is not None:
            cells[START] = start
        if end is not None:
            cells[END] = end
        cells[MEASURED] = _measured(cells)
        lines[index] = _row(cells)
        return True
    return False


def add_log_row(text: str, row: str) -> str:
    if LOG_HEADING not in text:
        text = text.rstrip("\n") + f"\n\n{LOG_HEADING}\n\n{LOG_INTRO}\n\n{LOG_HEADER}\n"
    return text.rstrip("\n") + "\n" + row + "\n"


def read_table(root: Path) -> str:
    path = root / TIMETABLE
    return path.read_text(encoding="utf-8") if path.is_file() else "# Timetable\n"


def write_table(root: Path, text: str) -> None:
    path = root / TIMETABLE
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def record(root: Path, event: str, ident: str, now: datetime) -> dict[str, Any]:
    timestamp = stamp(now)
    minutes = clock_minutes(root, now)
    lines = read_table(root).splitlines()
    if event == "stage-start":
        set_stage(lines, ident, start=timestamp)
    elif event == "stage-end":
        set_stage(lines, ident, end=timestamp)
    clock = " |" if minutes is None else f" {minutes} |"
    write_table(root, add_log_row("\n".join(lines) + "\n", f"| {timestamp} | {event} | {ident} |{clock}"))
    return {"event": event, "id": ident, "timestamp": timestamp, "clock_minutes": minutes}


def progress_timings(path: Path) -> dict[str, dict[str, Any]]:
    match = STATE_BLOCK.search(path.read_text(encoding="utf-8"))
    if match is None:
        raise ValueError(f"{path}: no State block")
    timings = json.loads(match.group(1)).get("timings", {})
    return {str(k): v for k, v in timings.items() if isinstance(v, dict)}


def import_progress(root: Path, progress: Path) -> list[str]:
    lines = read_table(root).splitlines()
    done = []
    for stage, timing in sorted(progress_timings(progress).items(), key=lambda item: int(item[0])):
        start, end = timing.get("start"), timing.get("end")
        if set_stage(
            lines, stage, start=stamp(parse_time(start)) if start else None, end=end and stamp(parse_time(end))
        ):
            done.append(stage)
    write_table(root, "\n".join(lines) + "\n")
    return done


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Time logger of the build.")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    sub = parser.add_subparsers(dest="cmd", required=True)
    for name in ("stage-start", "stage-end"):
        sub.add_parser(name).add_argument("--stage", required=True, type=int)
    sub.add_parser("card-end").add_argument("--card", required=True)
    sub.add_parser("import-progress").add_argument("--progress", required=True, type=Path)
    for command in sub.choices.values():
        command.add_argument("--root", type=Path, default=argparse.SUPPRESS)
    return parser


def main(argv: list[str] | None = None, now: datetime | None = None) -> int:
    args = _parser().parse_args(argv)
    root = args.root.resolve()
    if args.cmd == "import-progress":
        try:
            done = import_progress(root, args.progress)
        except (OSError, ValueError) as error:
            print(f"timelog: {error}", file=sys.stderr)
            return 2
        print(f"timelog: stages {', '.join(done) or 'none'} copied from {args.progress.name}")
        return 0
    ident = str(args.stage) if args.cmd != "card-end" else args.card
    result = record(root, args.cmd, ident, now or datetime.now(UTC))
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
