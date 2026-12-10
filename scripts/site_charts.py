"""The charts of the site, as inline SVG. Each chart reads its rows from a site CSV file."""

from __future__ import annotations

import re
from html import escape

WIDTH, LABEL_W, RIGHT = 760, 280, 70
NUMBER = re.compile(r"-?\d+(?:\.\d+)?")
TILES = {
    "recall_missing": ("Missing information found", "{hits} of {total} missing elements, over the 5 runs"),
    "false_alarms_per_complete": ("False warnings", "{hits} of {total} runs on complete referrals showed a gap"),
    "pass_k": ("Same right answer each time", "Chance that a case is right in all 5 runs"),
}
GOAL = {"<=": "or less", ">=": "or more"}
Row = dict[str, str]


def first_number(text: str) -> float | None:
    found = NUMBER.search(text)
    return float(found.group()) if found else None


def svg(height: int, label: str, body: str) -> str:
    return (
        f'<svg class="viz" viewBox="0 0 {WIDTH} {height}" role="img" aria-label="{escape(label)}">'
        f"<title>{escape(label)}</title>{body}</svg>"
    )


def bar(x: float, y: float, w: float, h: float, cls: str, tip: str) -> str:
    return (
        f'<rect class="{cls}" x="{x:.1f}" y="{y:.1f}" width="{max(w, 1):.1f}" height="{h}" rx="3">'
        f"<title>{escape(tip)}</title></rect>"
    )


def text(x: float, y: float, value: str, cls: str = "t", anchor: str = "start") -> str:
    return f'<text class="{cls}" x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}">{escape(value)}</text>'


def legend(items: list[tuple[str, str]]) -> str:
    keys = "".join(f'<span><i class="key {cls}"></i>{escape(name)}</span>' for cls, name in items)
    return f'<p class="legend">{keys}</p>'


def percent(value: float) -> str:
    return f"{value * 100:.0f}%"


def goal(target: str) -> str:
    op, number = target.split()
    return f"Goal: {percent(float(number))} {GOAL[op]}"


def tiles(rows: list[Row]) -> str:
    out = []
    by_metric = {r["metric"]: r for r in rows}
    for metric, (name, detail) in TILES.items():
        row = by_metric.get(metric)
        if row is None:
            continue
        base = first_number(row["baseline"])
        rules = f"Rules alone: {percent(base)}" if base is not None else "Rules alone: none"
        out.append(
            f'<div class="tile"><p class="tile-name">{name}</p>'
            f'<p class="tile-value">{percent(float(row["model"]))}</p>'
            f'<p class="tile-detail">{escape(detail.format(**row))}</p>'
            f'<p class="tile-base">{rules} · {escape(goal(row["target"]))}</p></div>'
        )
    return f'<div class="tiles">{"".join(out)}</div>'


def strip(rows: list[Row]) -> str:
    size, step = 28, 34
    body = []
    for i, row in enumerate(rows):
        cls, mark = ("pass", "✓") if row["result"] == "PASS" else ("fail", "✕")
        x = 10 + i * step
        body.append(bar(x, 6, size, size, f"cell {cls}", f"{row['id']} ({row['tags']}): {row['result']}"))
        body.append(text(x + size / 2, 25, mark, "on", "middle"))
        body.append(text(x + size / 2, 50, row["id"].removeprefix("case-"), "m", "middle"))
    passed = sum(r["result"] == "PASS" for r in rows)
    return svg(58, f"{passed} of {len(rows)} cases pass in all runs", "".join(body))


def duration(minutes: float) -> str:
    if minutes < 60:
        return f"{minutes:g} min"
    hours, rest = divmod(round(minutes), 60)
    return f"{hours}h {rest}min" if rest else f"{hours}h"


def hbars(
    rows: list[tuple[str, list[tuple[float, str, str]]]], top: float, value_label: str = "", right: int = RIGHT
) -> tuple[str, int]:
    scale = (WIDTH - LABEL_W - right) / top
    body, y = [], 8
    for label, values in rows:
        body.append(text(LABEL_W - 10, y + 8 * len(values) + 2, label, "t", "end"))
        for value, cls, tip in values:
            body.append(bar(LABEL_W, y, value * scale, 9, cls, tip))
            y += 11
        shown = value_label.format(*(duration(v) for v, _, _ in values)) if value_label else duration(values[-1][0])
        body.append(text(LABEL_W + max(v for v, _, _ in values) * scale + 6, y - 2, shown, "m"))
        y += 12
    return "".join(body), y


def timeline(rows: list[Row]) -> str:
    data = [
        (
            f"{r['stage']} {r['name']}",
            [
                (float(r["planned_min"]), "plan", f"Stage {r['stage']}: planned {duration(float(r['planned_min']))}"),
                (
                    float(r["measured_min"]),
                    "done",
                    f"Stage {r['stage']}: measured {duration(float(r['measured_min']))}",
                ),
            ],
        )
        for r in rows
    ]
    top = max(v for _, values in data for v, _, _ in values)
    body, height = hbars(data, top, "{1} of {0}", 120)
    keys = legend([("plan", "Planned before the build"), ("done", "Measured by the clock")])
    return keys + svg(height, "Planned and measured minutes for each stage", body)


def latency(rows: list[Row], target: float, measured: float) -> str:
    scale = (WIDTH - LABEL_W - RIGHT) / (target * 1.1)
    body, x = [text(LABEL_W - 10, 30, "Budget for each step", "t", "end")], float(LABEL_W)
    for i, row in enumerate(rows, 1):
        w = float(row["budget_s"]) * scale
        body.append(bar(x, 16, w - 2, 22, f"s{i}", f"{row['step']}: {row['budget_s']} s"))
        x += w
    total = sum(float(r["budget_s"]) for r in rows)
    tx = LABEL_W + target * scale
    body.append(text(max(x, tx) + 8, 32, f"{total:g} s", "m"))
    model = next(float(r["budget_s"]) for r in rows if "model" in r["step"].lower())
    body.append(text(LABEL_W - 10, 74, "Model call, measured p95", "t", "end"))
    body.append(bar(LABEL_W, 60, measured * scale, 22, "done", f"Measured p95 {measured} s, budget {model} s"))
    body.append(text(LABEL_W + measured * scale + 6, 76, f"{measured:g} s", "m"))
    body.append(f'<path class="target" d="M{tx:.1f} 8V92"/>')
    body.append(text(tx, 106, f"Target {target:g} s", "m", "middle"))
    keys = legend([(f"s{i}", r["step"]) for i, r in enumerate(rows, 1)] + [("done", "Measured")])
    return svg(112, "Latency budget against the target", "".join(body)) + keys


def bullets(rows: list[Row]) -> str:
    body, y = [], 8
    for row in rows:
        value, target = float(row["value"]), float(row["target"])
        top = max(value, target) * 1.25
        scale = (WIDTH - LABEL_W - RIGHT) / top
        body.append(text(LABEL_W - 10, y + 15, row["signal"], "t", "end"))
        body.append(bar(LABEL_W, y, top * scale, 22, "track", f"Scale 0 to {top:g}"))
        body.append(bar(LABEL_W, y + 7, value * scale, 8, "done", f"Baseline {row['value']} {row['unit']}"))
        body.append(f'<path class="target" d="M{LABEL_W + target * scale:.1f} {y}V{y + 22}"/>')
        body.append(text(LABEL_W + top * scale + 6, y + 15, f"{value:g} {row['unit']}", "m"))
        y += 34
    keys = legend([("done", "Baseline here"), ("target", "Target")])
    return svg(y, "Signals: the baseline of this repo against the target", "".join(body)) + keys


def hours(rows: list[Row]) -> str:
    data = [(r["part"], [(float(r["minutes"]), "done", f"{r['part']}: {duration(float(r['minutes']))}")]) for r in rows]
    body, height = hbars(data, max(v[0][0] for _, v in data))
    return svg(height, "Active minutes for each part of the work", body)
