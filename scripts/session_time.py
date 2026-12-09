"""Active development time from Claude Code session logs, without waits for a person.

Usage: session_time.py --logs DIR [--split ISO-TIME ...]

DIR is the Claude Code project folder of this repo, for example
~/.claude/projects/-Users-<name>-git-acme-reference-check.

Rules:
- A turn of a main session starts at a message that is not a tool result. It ends at the
  last assistant event or tool result before the next such message.
- An agent log (DIR/*/subagents/**/*.jsonl, not journal.jsonl) counts from its first to its
  last event.
- Overlapping intervals count once. A gap with no turn and no agent is a wait, not work.

Prints minutes: the main turns, the agents, the active total, the wall clock and, for each
--split time, the active minutes before and after it.

Exit codes: 0 = good, 2 = the folder has no session log.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Iterable
from datetime import UTC, datetime
from itertools import pairwise
from pathlib import Path
from typing import Any

Interval = tuple[float, float]


def stamp(text: str) -> float:
    return datetime.fromisoformat(text.replace("Z", "+00:00")).timestamp()


def read_events(path: Path) -> list[dict[str, Any]]:
    events = []
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            item = json.loads(line)
        except ValueError:
            continue
        if isinstance(item, dict) and "timestamp" in item:
            events.append(item)
    return sorted(events, key=lambda e: stamp(e["timestamp"]))


def is_tool_result(event: dict[str, Any]) -> bool:
    content = event.get("message", {}).get("content")
    return isinstance(content, list) and any(isinstance(c, dict) and c.get("type") == "tool_result" for c in content)


def is_prompt(event: dict[str, Any]) -> bool:
    return event.get("type") == "user" and not is_tool_result(event)


def is_work(event: dict[str, Any]) -> bool:
    return event.get("type") == "assistant" or (event.get("type") == "user" and is_tool_result(event))


def turns(events: list[dict[str, Any]]) -> list[Interval]:
    starts = [i for i, e in enumerate(events) if is_prompt(e)]
    out = []
    for a, b in zip(starts, [*starts[1:], len(events)], strict=True):
        work = [e for e in events[a:b] if is_work(e)]
        if work:
            out.append((stamp(events[a]["timestamp"]), stamp(work[-1]["timestamp"])))
    return out


def span(events: list[dict[str, Any]]) -> list[Interval]:
    if not events:
        return []
    return [(stamp(events[0]["timestamp"]), stamp(events[-1]["timestamp"]))]


def union(intervals: Iterable[Interval]) -> float:
    total, current = 0.0, None
    for start, end in sorted(intervals):
        if current is not None and start <= current[1]:
            current = (current[0], max(current[1], end))
            continue
        if current is not None:
            total += current[1] - current[0]
        current = (start, end)
    return total + (current[1] - current[0] if current is not None else 0.0)


def clip(intervals: Iterable[Interval], low: float, high: float) -> list[Interval]:
    return [(max(s, low), min(e, high)) for s, e in intervals if min(e, high) > max(s, low)]


def collect(logs: Path) -> tuple[list[Interval], list[Interval]]:
    main = [iv for f in sorted(logs.glob("*.jsonl")) for iv in turns(read_events(f))]
    agents = [
        iv
        for f in sorted(logs.glob("*/subagents/**/*.jsonl"))
        if f.name != "journal.jsonl"
        for iv in span(read_events(f))
    ]
    return main, agents


def minutes(seconds: float) -> str:
    return f"{seconds / 60:.1f}"


def report(logs: Path, splits: list[str]) -> list[str]:
    main, agents = collect(logs)
    every = main + agents
    if not every:
        return []
    first, last = min(s for s, _ in every), max(e for _, e in every)
    lines = [
        f"main turns: {minutes(union(main))} min",
        f"agents: {minutes(union(agents))} min ({len(agents)} agent logs)",
        f"active total: {minutes(union(every))} min",
        f"wall clock: {minutes(last - first)} min",
    ]
    edges = [first, *sorted(stamp(s) for s in splits), last]
    for low, high in pairwise(edges):
        start = datetime.fromtimestamp(low, UTC).isoformat(timespec="minutes")
        lines.append(f"active from {start}: {minutes(union(clip(every, low, high)))} min")
    return lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--logs", type=Path, required=True)
    parser.add_argument("--split", action="append", default=[])
    args = parser.parse_args(argv)
    lines = report(args.logs, args.split)
    if not lines:
        print(f"session_time: no session log in {args.logs}", file=sys.stderr)
        return 2
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
