from __future__ import annotations

import csv
import io
import re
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
LATENCY_FIELDS = ["step", "budget_s"]
SIGNAL_FIELDS = ["signal", "value", "target", "unit"]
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


def latency_rows(architecture_file: Path) -> list[dict[str, str]]:
    text = architecture_file.read_text(encoding="utf-8")
    part = text[text.index("### Latency budget") : text.index("\n## ", text.index("### Latency budget"))]
    return [{"step": c[0], "budget_s": c[1]} for c in table_rows(part)[1:] if c[0] != "Sum"]


def baseline_text(cell: str, guardrails: str, mutation: str) -> str:
    if cell == "Measured PR signals table":
        return next(row[1] for row in table_rows(guardrails) if row[0] == "Median changed lines per PR")
    if cell == "[mutation.md](mutation.md)":
        return next(line for line in mutation.splitlines() if line.startswith("- Score:"))
    return cell


def signal_rows(guardrails_file: Path) -> list[dict[str, str]]:
    text = guardrails_file.read_text(encoding="utf-8")
    mutation = (guardrails_file.parent / "mutation.md").read_text(encoding="utf-8")
    part = text[text.index("### How we know the practices work") :]
    rows = []
    for cells in table_rows(part[: part.index("\n### ", 10)])[1:]:
        target = NUMBER.search(cells[1])
        value = NUMBER.search(baseline_text(cells[2], text, mutation))
        if target and value and float(target.group()) > 0:
            unit = "%" if "%" in cells[1] else "lines"
            rows.append({"signal": cells[0], "value": value.group(), "target": target.group(), "unit": unit})
    return rows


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
        "evals": to_csv(EVAL_FIELDS, evals),
        "key": to_csv(EVAL_FIELDS, key_rows(evals)),
        "review": to_csv(REVIEW_FIELDS, review_rows(root / "eval" / "cases.yaml", root / "eval" / "RESULTS.md")),
        "cases": to_csv(CASE_FIELDS, case_rows(root / "eval" / "cases.yaml")),
        "latency": to_csv(LATENCY_FIELDS, latency_rows(root / "docs" / "architecture.md")),
        "signals": to_csv(SIGNAL_FIELDS, signal_rows(root / "docs" / "guardrails.md")),
    }
