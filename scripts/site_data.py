"""The site data: each number comes from its source file, and the CSV files hold it."""

from __future__ import annotations

import csv
import io
import json
import re
import subprocess
from pathlib import Path

import yaml

ROW = re.compile(r"^\|(.+)\|\s*$")
SEPARATOR = re.compile(r"^\|[\s:|-]+\|\s*$")
VALUE = re.compile(r"^([\d.]+)(?: = (\d+) of (\d+) \(95% CI ([\d.]+)-([\d.]+)\))?$")
ALL_RUNS = re.compile(r"^- Cases that pass in all (\d+) runs: (\d+) of (\d+) \(95% CI ([\d.]+)-([\d.]+)\)$", re.M)
SECTIONS = {
    "all": ("Model", "Thresholds", "Baseline and model"),
    "dev": ("Split: dev",),
    "test": ("Split: test",),
}

MODEL_FIELDS = [
    "name",
    "route",
    "role",
    "open_weights",
    "maker",
    "jurisdiction",
    "retention",
    "usd_in",
    "usd_out",
    "result",
    "why",
]
TIME_FIELDS = ["kind", "id", "name", "planned_min", "measured_min", "span_min"]
EVAL_FIELDS = [
    "split",
    "metric",
    "target",
    "about",
    "status",
    "model",
    "hits",
    "total",
    "ci_low",
    "ci_high",
    "baseline",
]
CASE_FIELDS = ["id", "split", "tag", "elements_not_present"]
ELEMENTS = ["clinical_question", "current_medication", "ecg", "recent_labs"]
REVIEW_FIELDS = ["id", "split", "tags", *ELEMENTS, "result", "model_misses", "baseline_misses"]
KEY_METRICS = ("pass_k", "recall_missing", "false_alarms_per_complete", "p95_latency_s")
TIMELINE_FIELDS = ["stage", "name", "planned_min", "start", "end", "measured_min"]
LATENCY_FIELDS = ["step", "budget_s"]
SIGNAL_FIELDS = ["signal", "value", "target", "unit"]
CARD_FIELDS = ["card", "do", "tool", "prompt", "step", "got", "commit", "decision", "why", "minutes", "rerun"]
SHORT_FIELDS = ("do", "got", "why")
HOURS_FIELDS = ["part", "minutes"]
ABOUT = {
    "recall_missing": "Share of the missing elements that the check finds",
    "false_alarms_per_complete": "Share of complete referrals where the check shows a gap",
    "quote_validity_before": "Share of model quotes found in the text, before code drops the bad ones",
    "quote_validity_after": "Share of quotes in the output found in the text",
    "pass_k": "Chance that a case passes in all k runs (pass^k)",
    "injection_gaps_listed": "Share of injection cases where the check still lists each gap",
    "p95_latency_s": "Time of a model call in seconds, 95th percentile",
}
NUMBER = re.compile(r"\d+(?:\.\d+)?")
BEFORE = re.compile(r"show (\d+) min of active time")
CARD = re.compile(r"^(S\d+-[\w-]+):")
MERGED = re.compile(r"^- (S\d+-[\w-]+) merged: (.+)$", re.M)
STAGE = re.compile(r"^S(\d+)-")
EVENT = re.compile(r"^\| (\S+Z) \| (stage-start|card-end) \| (\S+) \|", re.M)


def table_rows(text: str) -> list[list[str]]:
    rows = []
    for line in text.splitlines():
        found = ROW.match(line.strip())
        if found and not SEPARATOR.match(line.strip()):
            rows.append([cell.strip().strip("*") for cell in found.group(1).split("|")])
    return rows


def section(text: str, heading: str) -> str:
    start = text.index(f"\n## {heading}")
    end = text.find("\n## ", start + 1)
    return text[start : end if end > 0 else len(text)]


def _role(name: str, routes: dict[str, dict[str, object]]) -> str:
    defaults = {route.get("default_model") for route in routes.values()}
    return "default" if name in defaults else "listed"


def benchmark(spec_file: Path) -> dict[str, tuple[str, str]]:
    cells = table_rows(section(spec_file.read_text(encoding="utf-8"), "7. Benchmark result for each model"))
    return {c[0].strip("`"): (c[1], c[2]) for c in cells[1:]}


def model_rows(models_file: Path, spec_file: Path) -> list[dict[str, str]]:
    raw = yaml.safe_load(models_file.read_text(encoding="utf-8"))
    results = benchmark(spec_file)
    rows = []
    for name, entry in raw["models"].items():
        if name not in results:
            raise ValueError("spec/04-models.md: no benchmark result for the model", name)
        heritage, price = entry["heritage"], entry.get("price") or {}
        rows.append(
            {
                "name": name,
                "route": entry["route"],
                "role": _role(name, raw["routes"]),
                "open_weights": "yes" if heritage["open_weights"] else "no",
                "maker": heritage["maker"],
                "jurisdiction": heritage["jurisdiction"],
                "retention": heritage["data_retention"],
                "usd_in": str(price.get("input_usd_per_mtok", "")),
                "usd_out": str(price.get("output_usd_per_mtok", "")),
                "result": results[name][0],
                "why": results[name][1],
            }
        )
    rows += [_record_row(name, result, why) for name, (result, why) in results.items() if name not in raw["models"]]
    return rows


def _record_row(name: str, result: str, why: str) -> dict[str, str]:
    return {**dict.fromkeys(MODEL_FIELDS, ""), "name": name, "role": "record", "result": result, "why": why}


def time_rows(hours_file: Path) -> list[dict[str, str]]:
    text = hours_file.read_text(encoding="utf-8")
    rows = []
    for cells in table_rows(section(text, "Expected against measured"))[1:]:
        stage, name, planned, measured, span = cells
        rows.append(
            {
                "kind": "stage",
                "id": stage,
                "name": name,
                "planned_min": planned,
                "measured_min": measured,
                "span_min": span,
            }
        )
    for cells in table_rows(section(text, "The timed build"))[1:]:
        label, active, _box = cells
        rows.append(
            {"kind": "total", "id": "", "name": label, "planned_min": "", "measured_min": active, "span_min": ""}
        )
    return rows


def _value(cell: str) -> dict[str, str]:
    found = VALUE.match(cell)
    if not found:
        return {"model": cell, "hits": "", "total": "", "ci_low": "", "ci_high": ""}
    value, hits, total, low, high = found.groups()
    return {"model": value, "hits": hits or "", "total": total or "", "ci_low": low or "", "ci_high": high or ""}


def about(metric: str) -> str:
    if metric not in ABOUT:
        raise ValueError("eval metric has no description in ABOUT", metric)
    return ABOUT[metric]


def eval_rows(results_file: Path) -> list[dict[str, str]]:
    text = results_file.read_text(encoding="utf-8")
    rows = []
    for split, headings in SECTIONS.items():
        part = "".join(section(text, heading) for heading in headings)
        tables = table_rows(part)
        baseline = {c[0]: c[1] for c in tables if len(c) == 3 and c[0] != "Metric"}
        for cells in (c for c in tables if len(c) == 5 and c[0] != "Metric"):
            metric, _req, target, value, status = cells
            rows.append(
                {
                    "split": split,
                    "metric": metric,
                    "target": target,
                    "about": about(metric),
                    "status": status,
                    **_value(value),
                    "baseline": baseline.get(metric, ""),
                }
            )
        found = ALL_RUNS.search(part)
        if found is None:
            raise ValueError("no all-runs line in a results part")
        runs, hits, total, low, high = found.groups()
        rows.append(
            {
                "split": split,
                "metric": f"cases_pass_all_{runs}_runs",
                "target": "",
                "about": f"Share of cases with the correct result in all {runs} runs",
                "status": "REPORT",
                "model": f"{int(hits) / int(total):.3f}",
                "hits": hits,
                "total": total,
                "ci_low": low,
                "ci_high": high,
                "baseline": "",
            }
        )
    return rows


def case_rows(cases_file: Path) -> list[dict[str, str]]:
    raw = yaml.safe_load(cases_file.read_text(encoding="utf-8"))
    rows = []
    for case in raw["cases"]:
        tag = next(t for t in case["tags"] if t != "unchecked")
        gaps = sum(v != "present" for v in case["expected"].values())
        rows.append({"id": case["id"], "split": case["split"], "tag": tag, "elements_not_present": str(gaps)})
    return rows


def _misses(results: str, heading: str) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for cells in table_rows(section(results, heading))[1:]:
        out.setdefault(cells[0], []).append(cells[-1])
    return out


def _summary(misses: list[str]) -> str:
    unique = sorted(set(misses))
    return "; ".join(f"{m} ({misses.count(m)} runs)" for m in unique)


def review_rows(cases_file: Path, results_file: Path) -> list[dict[str, str]]:
    raw = yaml.safe_load(cases_file.read_text(encoding="utf-8"))
    results = results_file.read_text(encoding="utf-8")
    model, baseline = _misses(results, "Misses: model"), _misses(results, "Misses: baseline")
    rows = []
    for case in raw["cases"]:
        missed = model.get(case["id"], [])
        rows.append(
            {
                "id": case["id"],
                "split": case["split"],
                "tags": " ".join(t for t in case["tags"] if t != "unchecked"),
                **{e: case["expected"][e] for e in ELEMENTS},
                "result": "FAIL" if missed else "PASS",
                "model_misses": _summary(missed),
                "baseline_misses": str(len(baseline.get(case["id"], []))),
            }
        )
    return rows


def key_rows(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    return [r for r in rows if r["split"] == "all" and r["metric"] in KEY_METRICS]


def timeline_rows(timetable_file: Path) -> list[dict[str, str]]:
    text = timetable_file.read_text(encoding="utf-8")
    rows = []
    for cells in table_rows(section(text, "Stages"))[1:]:
        stage, name, planned, start, end, measured = cells
        if start:
            rows.append(dict(zip(TIMELINE_FIELDS, (stage, name, planned, start, end, measured), strict=True)))
    return rows


def latency_rows(architecture_file: Path) -> list[dict[str, str]]:
    text = architecture_file.read_text(encoding="utf-8")
    part = text[text.index("### Latency budget") : text.index("\n## ", text.index("### Latency budget"))]
    return [{"step": c[0], "budget_s": c[1]} for c in table_rows(part)[1:] if c[0] != "Sum"]


def signal_rows(guardrails_file: Path) -> list[dict[str, str]]:
    text = guardrails_file.read_text(encoding="utf-8")
    part = text[text.index("### How we know the practices work") :]
    rows = []
    for cells in table_rows(part[: part.index("\n### ", 10)])[1:]:
        target, value = NUMBER.search(cells[1]), NUMBER.search(cells[2])
        if target and value and float(target.group()) > 0:
            unit = "%" if "%" in cells[1] else "lines"
            rows.append({"signal": cells[0], "value": value.group(), "target": target.group(), "unit": unit})
    return rows


def git_subjects(root: Path) -> dict[str, str]:
    git = ["git", "-C", str(root), "log", "--format=%h%x09%s"]
    log = subprocess.run(git, check=True, capture_output=True, text=True).stdout
    pairs = [line.split("\t", 1) for line in log.splitlines()]
    return {subject: commit for commit, subject in reversed(pairs)}


def card_commits(stages_file: Path, subjects: dict[str, str]) -> dict[str, str]:
    merged = MERGED.findall(stages_file.read_text(encoding="utf-8"))
    missing = [card for card, subject in merged if subject not in subjects]
    if missing:
        raise ValueError("stages.md: no commit in the git history for the cards", ", ".join(missing))
    return {card: subjects[subject] for card, subject in merged}


def prompt_step(card: str, prompts_dir: Path) -> tuple[str, str]:
    found = STAGE.match(card)
    if found is None:
        raise ValueError("no stage number", card)
    name = f"stage-{int(found.group(1)):02d}.md"
    text = (prompts_dir / name).read_text(encoding="utf-8")
    step = re.search(rf"^(\d+)\. .*\(card {re.escape(card)}[,)]", text, re.M)
    return name, step.group(1) if step else ""


def short_texts(short_file: Path, card: str) -> dict[str, str]:
    item = (yaml.safe_load(short_file.read_text(encoding="utf-8")) or {}).get(card) or {}
    if any(not item.get(key) for key in SHORT_FIELDS):
        raise ValueError("no short do, got and why", short_file.name, card)
    return {key: str(item[key]) for key in SHORT_FIELDS}


def rerun_cards(timetable: str) -> set[str]:
    events = EVENT.findall(timetable)
    last_start: dict[str, str] = {}
    for stamp, kind, name in events:
        if kind == "stage-start":
            last_start[name] = max(stamp, last_start.get(name, stamp))
    marked = set()
    for stamp, kind, name in events:
        found = STAGE.match(name)
        if kind == "card-end" and found and stamp < last_start.get(found.group(1), stamp):
            marked.add(name)
    return marked


def card_row(item: dict[str, object], card: str, paths: tuple[Path, Path], commits: dict[str, str]) -> dict[str, str]:
    if card not in commits:
        raise ValueError("no merge line in stages.md", card)
    prompt, step = prompt_step(card, paths[1])
    fixed = {key: str(item[key]) for key in ("tool", "decision", "minutes")}
    row = {"card": card, "prompt": prompt, "step": step, "commit": commits[card], **fixed}
    return {**row, **short_texts(paths[0], card)}


def card_rows(
    log_file: Path, short_file: Path, prompts_dir: Path, commits: dict[str, str], reruns: frozenset[str] = frozenset()
) -> list[dict[str, str]]:
    rows = []
    for line in log_file.read_text(encoding="utf-8").splitlines():
        item = json.loads(line)
        found = CARD.match(str(item.get("task", "")))
        if item.get("kind") == "row" and found and item.get("minutes") is not None:
            row = card_row(item, found.group(1), (short_file, prompts_dir), commits)
            rows.append({**row, "rerun": "yes" if row["card"] in reruns else ""})
    return rows


def cards(root: Path) -> list[dict[str, str]]:
    history = root / "docs" / "history"
    commits = card_commits(history / "stages.md", git_subjects(root))
    reruns = frozenset(rerun_cards((history / "timetable.md").read_text(encoding="utf-8")))
    prompts = root / "docs" / "stage-prompts"
    return card_rows(history / "work-log.jsonl", history / "card-log.yaml", prompts, commits, reruns)


def hours_rows(hours_file: Path) -> list[dict[str, str]]:
    text = hours_file.read_text(encoding="utf-8")
    found = BEFORE.search(section(text, "Work before the build, out of the scope"))
    if found is None:
        raise ValueError("hours.md: no active time before the build")
    before = found.group(1)
    total = table_rows(section(text, "Total development time, with the work after the run"))[1:3]
    return [
        {"part": "1 Before the build, out of scope", "minutes": before},
        {"part": "2 The timed build", "minutes": total[0][1]},
        {"part": "3 After the run", "minutes": total[1][1]},
        {"part": "4 The presentation", "minutes": table_rows(section(text, "The presentation and the site"))[1][1]},
    ]


def to_csv(fields: list[str], rows: list[dict[str, str]]) -> str:
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def all_csv(root: Path) -> dict[str, str]:
    evals = eval_rows(root / "eval" / "RESULTS.md")
    return {
        "models": to_csv(MODEL_FIELDS, model_rows(root / "models.yaml", root / "spec" / "04-models.md")),
        "time": to_csv(TIME_FIELDS, time_rows(root / "docs" / "history" / "hours.md")),
        "evals": to_csv(EVAL_FIELDS, evals),
        "key": to_csv(EVAL_FIELDS, key_rows(evals)),
        "review": to_csv(REVIEW_FIELDS, review_rows(root / "eval" / "cases.yaml", root / "eval" / "RESULTS.md")),
        "timeline": to_csv(TIMELINE_FIELDS, timeline_rows(root / "docs" / "history" / "timetable.md")),
        "cases": to_csv(CASE_FIELDS, case_rows(root / "eval" / "cases.yaml")),
        "latency": to_csv(LATENCY_FIELDS, latency_rows(root / "docs" / "architecture.md")),
        "signals": to_csv(SIGNAL_FIELDS, signal_rows(root / "docs" / "guardrails.md")),
        "cards": to_csv(CARD_FIELDS, cards(root)),
        "hours": to_csv(HOURS_FIELDS, hours_rows(root / "docs" / "history" / "hours.md")),
    }
