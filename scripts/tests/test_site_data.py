import csv
import io
import re
from pathlib import Path

import pytest
import yaml
from site_data import about, all_csv, model_rows

pytestmark = pytest.mark.req("B-M40")

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
RESULTS = (ROOT / "eval" / "RESULTS.md").read_text(encoding="utf-8")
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


def test_each_case_has_one_row(tables: dict[str, list[dict[str, str]]]) -> None:
    assert len(tables["cases"]) == 32


def test_each_review_row_matches_its_labels_and_its_misses(tables: dict[str, list[dict[str, str]]]) -> None:
    cases = yaml.safe_load((ROOT / "eval" / "cases.yaml").read_text(encoding="utf-8"))["cases"]
    model_misses = RESULTS[RESULTS.index("## Misses: model") : RESULTS.index("## Misses: baseline")]
    rows = {r["id"]: r for r in tables["review"]}
    assert len(rows) == len(cases) == 32
    for case in cases:
        row = rows[case["id"]]
        assert {e: row[e] for e in case["expected"]} == case["expected"]
        assert row["result"] == ("FAIL" if f"| {case['id']} |" in model_misses else "PASS")


def test_the_key_rows_are_rows_of_the_evals_table(tables: dict[str, list[dict[str, str]]]) -> None:
    assert tables["key"]
    assert all(row in tables["evals"] for row in tables["key"])


def test_the_latency_rows_add_up_to_the_sum_of_the_budget(tables: dict[str, list[dict[str, str]]]) -> None:
    total = sum(float(r["budget_s"]) for r in tables["latency"])
    assert f"| **Sum** | **{total:.2f}** |" in (ROOT / "docs" / "architecture.md").read_text(encoding="utf-8")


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


def test_the_signals_follow_the_doc_to_the_measured_numbers(tables: dict[str, list[dict[str, str]]]) -> None:
    guardrails = (ROOT / "docs" / "guardrails.md").read_text(encoding="utf-8")
    score = (ROOT / "docs" / "mutation.md").read_text(encoding="utf-8").split("- Score: ")[1].split(" ")[0]
    median = guardrails.split("| Median changed lines per PR | ")[1].split(" ")[0]
    found = [(r["value"], r["target"], r["unit"]) for r in tables["signals"]]
    assert found == [(median, "300", "lines"), (score, "80", "%")]
