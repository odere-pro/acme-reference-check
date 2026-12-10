import pytest
from site_charts import bullets, duration, latency, tiles

pytestmark = pytest.mark.req("B-M40")


def test_the_latency_chart_shows_the_sum_the_target_and_the_measured_value() -> None:
    rows = [{"step": "Hook", "budget_s": "0.5"}, {"step": "AI Gateway and model call", "budget_s": "1.5"}]
    svg = latency(rows, 2.0, 1.723)
    assert ">2 s<" in svg and "Target 2 s" in svg and "1.723 s" in svg


def test_a_tile_shows_the_model_value_next_to_the_rules_only_value() -> None:
    rows = [{"metric": "pass_k", "model": "0.950", "baseline": "0.000", "target": ">= 0.95"}]
    out = tiles(rows)
    assert "95%" in out and "Rules alone: 0%" in out and "Goal: 95% or more" in out


def test_each_signal_has_a_bar_and_a_target_mark() -> None:
    svg = bullets([{"signal": "PR size", "value": "182.5", "target": "300", "unit": "lines"}])
    assert svg.count('class="target"') == 1 and "182.5 lines" in svg


def test_a_time_of_60_min_or_more_shows_in_hours() -> None:
    assert [duration(m) for m in (19.4, 59, 60, 177, 600)] == ["19.4 min", "59 min", "1h", "2h 57min", "10h"]
