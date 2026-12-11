import json
from pathlib import Path

import cost
import pytest

pytestmark = pytest.mark.req("B-S7")

MODELS = """\
schema: models
version: 1
routes:
  local: {kind: ollama, base_url: http://localhost:11434/v1}
models:
  local/free:
    route: local
    id: free
    price: {input_usd_per_mtok: 0, output_usd_per_mtok: 0, source: "local"}
  hosted/paid:
    route: local
    id: paid
    price: {input_usd_per_mtok: 2.0, output_usd_per_mtok: 10.0, source: "list price"}
  hosted/noprice:
    route: local
    id: noprice
"""


def write(tmp_path: Path, calls: list[dict[str, object]]) -> tuple[Path, Path]:
    models = tmp_path / "models.yaml"
    models.write_text(MODELS, encoding="utf-8")
    path = tmp_path / "calls.jsonl"
    path.write_text("".join(json.dumps(c) + "\n" for c in calls), encoding="utf-8")
    return path, models


def call(model: str, tin: int, tout: int, task: str = "model") -> dict[str, object]:
    return {"case_id": "c", "model": model, "input_tokens": tin, "output_tokens": tout, "task": task}


@pytest.mark.eval
def test_cost_per_call_uses_tokens_and_prices(tmp_path: Path) -> None:
    calls, models = write(tmp_path, [call("hosted/paid", 1000, 100), call("hosted/paid", 3000, 300)])
    rows = cost.summarise(cost.read_calls(calls), cost.read_prices(models))
    row = rows["hosted/paid"]
    assert row.calls == 2
    assert row.input_tokens == 4000
    assert row.output_tokens == 400
    assert row.total_usd == pytest.approx((4000 * 2.0 + 400 * 10.0) / 1_000_000)
    assert row.usd_per_call == pytest.approx((4000 * 2.0 + 400 * 10.0) / 1_000_000 / 2)


@pytest.mark.eval
def test_local_model_costs_zero(tmp_path: Path) -> None:
    calls, models = write(tmp_path, [call("local/free", 500, 50)])
    row = cost.summarise(cost.read_calls(calls), cost.read_prices(models))["local/free"]
    assert row.usd_per_call == 0
    assert row.price_source == "local"


@pytest.mark.eval
def test_zero_tokens_are_flagged_as_not_measured(tmp_path: Path) -> None:
    calls, models = write(tmp_path, [call("local/free", 0, 0)])
    row = cost.summarise(cost.read_calls(calls), cost.read_prices(models))["local/free"]
    assert row.tokens_measured is False


@pytest.mark.eval
def test_model_without_a_price_has_no_cost(tmp_path: Path) -> None:
    calls, models = write(tmp_path, [call("hosted/noprice", 10, 10)])
    row = cost.summarise(cost.read_calls(calls), cost.read_prices(models))["hosted/noprice"]
    assert row.usd_per_call is None


@pytest.mark.eval
def test_baseline_rows_are_skipped(tmp_path: Path) -> None:
    calls, models = write(tmp_path, [call("local/free", 1, 1), call("none", 0, 0, task="baseline")])
    rows = cost.summarise(cost.read_calls(calls), cost.read_prices(models))
    assert list(rows) == ["local/free"]


@pytest.mark.eval
def test_main_prints_one_line_per_model(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    calls, models = write(tmp_path, [call("hosted/paid", 1000, 100)])
    assert cost.main(["--calls", str(calls), "--models", str(models)]) == 0
    out = capsys.readouterr().out
    assert "hosted/paid" in out
    assert "usd_per_call=0.003000" in out


@pytest.mark.eval
def test_main_exits_2_on_a_missing_file(tmp_path: Path) -> None:
    assert cost.main(["--calls", str(tmp_path / "none.jsonl"), "--models", str(tmp_path / "none.yaml")]) == 2


@pytest.mark.eval
def test_repo_calls_give_a_cost_line(capsys: pytest.CaptureFixture[str]) -> None:
    root = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
    assert cost.main(["--calls", str(root / "eval" / "calls.jsonl"), "--models", str(root / "models.yaml")]) == 0
    assert "local/gemma4:e4b-mlx" in capsys.readouterr().out
