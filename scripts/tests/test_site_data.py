import csv
import io
import re
import subprocess
from pathlib import Path

import pytest
import yaml
from site_data import about, all_csv, card_commits, card_rows, model_rows, rerun_cards

pytestmark = pytest.mark.req("B-M40")

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
RESULTS = (ROOT / "eval" / "RESULTS.md").read_text(encoding="utf-8")
HOURS = (ROOT / "docs" / "history" / "hours.md").read_text(encoding="utf-8")
SPLIT_PART = {"all": "## Model", "dev": "## Split: dev", "test": "## Split: test"}


@pytest.fixture(scope="module")
def tables() -> dict[str, list[dict[str, str]]]:
    return {name: list(csv.DictReader(io.StringIO(text))) for name, text in all_csv(ROOT).items()}


def _first(pattern: str, text: str) -> str:
    found = re.search(pattern, text, re.M)
    assert found is not None, pattern
    return found.group(1)


def _part(split: str) -> str:
    start = RESULTS.index(SPLIT_PART[split])
    end = RESULTS.find("\n## Split", start + 1) if split != "all" else RESULTS.index("\n## Split")
    return RESULTS[start:end]


def test_each_eval_count_is_in_the_results_file(tables: dict[str, list[dict[str, str]]]) -> None:
    counted = [row for row in tables["evals"] if row["hits"]]
    assert len(counted) >= 15
    for row in counted:
        cell = f"{row['hits']} of {row['total']} (95% CI {row['ci_low']}-{row['ci_high']})"
        assert cell in _part(row["split"]), row["metric"]


def test_each_pass_k_equals_its_pass_line(tables: dict[str, list[dict[str, str]]]) -> None:
    pass_k = {row["split"]: row["model"] for row in tables["evals"] if row["metric"] == "pass_k"}
    assert pass_k == {split: _first(r"^- pass\^5: ([\d.]+)$", _part(split)) for split in SPLIT_PART}


def test_each_model_of_the_models_file_has_one_row(tables: dict[str, list[dict[str, str]]]) -> None:
    models = yaml.safe_load((ROOT / "models.yaml").read_text(encoding="utf-8"))["models"]
    listed = [row["name"] for row in tables["models"] if row["role"] != "record"]
    assert listed == list(models)


def test_benchmark_models_outside_the_models_file_are_record_rows(tables: dict[str, list[dict[str, str]]]) -> None:
    records = [row for row in tables["models"] if row["role"] == "record"]
    assert records
    assert all(row["route"] == "" and row["result"] for row in records)
    assert "local/qwen3.5:4b" in {row["name"] for row in records}


def test_the_total_row_equals_the_reported_total(tables: dict[str, list[dict[str, str]]]) -> None:
    reported = _first(r"^Reported total: (\d+) min", HOURS)
    totals = [row for row in tables["time"] if row["kind"] == "total"]
    assert float(totals[0]["measured_min"]) == float(reported)


def test_each_case_has_one_row(tables: dict[str, list[dict[str, str]]]) -> None:
    assert len(tables["cases"]) == 20


def test_each_review_row_matches_its_labels_and_its_misses(tables: dict[str, list[dict[str, str]]]) -> None:
    cases = yaml.safe_load((ROOT / "eval" / "cases.yaml").read_text(encoding="utf-8"))["cases"]
    model_misses = RESULTS[RESULTS.index("## Misses: model") : RESULTS.index("## Misses: baseline")]
    rows = {r["id"]: r for r in tables["review"]}
    assert len(rows) == len(cases) == 20
    for case in cases:
        row = rows[case["id"]]
        assert {e: row[e] for e in case["expected"]} == case["expected"]
        assert row["result"] == ("FAIL" if f"| {case['id']} |" in model_misses else "PASS")
    assert [r["id"] for r in tables["review"] if r["result"] == "FAIL"] == ["case-20"]


def test_the_key_rows_are_rows_of_the_evals_table(tables: dict[str, list[dict[str, str]]]) -> None:
    assert tables["key"]
    assert all(row in tables["evals"] for row in tables["key"])


def test_each_timed_stage_has_one_timeline_row(tables: dict[str, list[dict[str, str]]]) -> None:
    timetable = (ROOT / "docs" / "history" / "timetable.md").read_text(encoding="utf-8")
    stages = re.findall(r"^\| (\d+) \| .+ \| \d+ \| (\S+) \| (\S+) \|", timetable, re.M)
    assert [(r["stage"], r["start"], r["end"]) for r in tables["timeline"]] == stages


def test_the_latency_rows_add_up_to_the_sum_of_the_budget(tables: dict[str, list[dict[str, str]]]) -> None:
    total = sum(float(r["budget_s"]) for r in tables["latency"])
    assert f"| **Sum** | **{total:.2f}** |" in (ROOT / "docs" / "architecture.md").read_text(encoding="utf-8")


def test_each_card_row_has_the_template_fields_of_its_work_log_row(tables: dict[str, list[dict[str, str]]]) -> None:
    assert len(tables["cards"]) == 30
    assert all(int(r["minutes"]) > 0 for r in tables["cards"])
    keys = ("do", "tool", "prompt", "got", "commit", "decision", "why")
    assert all(r[key] for r in tables["cards"] for key in keys)
    first = tables["cards"][0]
    assert (first["card"], first["prompt"], first["step"], first["decision"]) == ("S6-data", "stage-06.md", "2", "kept")
    assert next(r["step"] for r in tables["cards"] if r["card"] == "S6-trace") == ""


def test_each_card_commit_is_its_merge_commit_in_the_git_history(tables: dict[str, list[dict[str, str]]]) -> None:
    stages = (ROOT / "docs" / "history" / "stages.md").read_text(encoding="utf-8")
    for row in tables["cards"]:
        subject = re.search(rf"^- {re.escape(row['card'])} merged: (.+)$", stages, re.M)
        command = ["git", "log", "-1", "--format=%s", row["commit"]]
        shown = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, check=True)
        assert subject and shown.stdout.strip() == subject.group(1), row["card"]


def test_a_card_that_ended_before_a_later_start_of_its_stage_has_a_rerun() -> None:
    timetable = "\n".join(
        [
            "| 2026-12-08T15:00:00Z | stage-start | 6 | 0 |",
            "| 2026-12-08T15:05:00Z | card-end | S6-a | 5 |",
            "| 2026-12-08T16:00:00Z | stage-start | 6 | 60 |",
            "| 2026-12-08T16:05:00Z | card-end | S6-b | 65 |",
            "| 2026-12-08T16:10:00Z | stage-start | 7 | 70 |",
            "| 2026-12-08T16:15:00Z | card-end | S7-a | 75 |",
        ]
    )
    assert rerun_cards(timetable) == {"S6-a"}


def test_the_cards_with_a_stage_rerun_are_the_early_stage_6_and_all_stage_7_cards(
    tables: dict[str, list[dict[str, str]]],
) -> None:
    marked = {r["card"] for r in tables["cards"] if r["rerun"] == "yes"}
    assert len(marked) == 18
    assert {"S6-data", "S6-trace", "S7-bundle", "S7-trace"} <= marked
    assert not marked & {"S6-hash", "S8-adapter", "S10-release"}


def test_a_card_without_a_commit_stops_the_build() -> None:
    with pytest.raises(ValueError, match="S6-data"):
        card_commits(ROOT / "docs" / "history" / "stages.md", {})


def test_a_card_without_a_short_text_stops_the_build(tmp_path: Path) -> None:
    (tmp_path / "card-log.yaml").write_text("S6-mask: {do: a, got: b, why: c}\n", encoding="utf-8")
    with pytest.raises(ValueError, match="S6-data"):
        log = ROOT / "docs" / "history" / "work-log.jsonl"
        card_rows(log, tmp_path / "card-log.yaml", ROOT / "docs" / "stage-prompts", {"S6-data": "0"})


def test_the_hours_rows_hold_the_four_parts(tables: dict[str, list[dict[str, str]]]) -> None:
    assert [r["minutes"] for r in tables["hours"]] == ["13", "177.0", "19.4", "60"]


def test_each_eval_metric_has_a_description_after_its_target(tables: dict[str, list[dict[str, str]]]) -> None:
    rows = tables["evals"]
    assert list(rows[0])[2:4] == ["target", "about"]
    assert all(r["about"] for r in rows)


def test_a_metric_without_a_description_stops_the_build() -> None:
    with pytest.raises(ValueError, match="no description"):
        about("new_metric")


def test_each_model_has_a_benchmark_result_and_a_reason(tables: dict[str, list[dict[str, str]]]) -> None:
    results = {r["name"]: r["result"] for r in tables["models"]}
    assert set(results.values()) <= {"Pass", "Too slow", "Fail", "Not measured"}
    assert results["local/gemma4:e4b-mlx"] == "Pass"
    assert all(r["why"] for r in tables["models"])


def test_a_model_without_a_benchmark_result_stops_the_build(tmp_path: Path) -> None:
    models = tmp_path / "models.yaml"
    models.write_text("models:\n  local/new:\n    route: local\n    heritage: {}\nroutes: {}\n", encoding="utf-8")
    with pytest.raises(ValueError, match="no benchmark result") as error:
        model_rows(models, ROOT / "spec" / "04-models.md")
    assert error.value.args[1] == "local/new"
