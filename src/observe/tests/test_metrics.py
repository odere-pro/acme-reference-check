import io
import json
from collections.abc import Iterator
from typing import Any

import pytest

from observe import BadMetricsMode, LogFieldError, MetricRow, event, setup_metrics, stop_metrics

pytestmark = pytest.mark.req("R-M10")

TABLE = {
    "model_call": MetricRow(labels=("model", "outcome"), histogram="ms"),
    "app_start": MetricRow(labels=("model",)),
}


@pytest.fixture(autouse=True)
def _no_meter_after_a_test() -> Iterator[None]:
    yield
    stop_metrics()


def _points(stream: io.StringIO) -> dict[str, list[dict[str, Any]]]:
    found: dict[str, list[dict[str, Any]]] = {}
    for line in stream.getvalue().split("\n}\n"):
        if not line.strip():
            continue
        data = json.loads(line if line.rstrip().endswith("}") else line + "\n}")
        for resource in data["resource_metrics"]:
            for scope in resource["scope_metrics"]:
                for metric in scope["metrics"]:
                    found.setdefault(metric["name"], []).extend(metric["data"]["data_points"])
    return found


def _console() -> io.StringIO:
    stream = io.StringIO()
    assert setup_metrics("console", TABLE, stream) is not None
    return stream


def test_an_event_of_the_table_gives_a_counter_and_a_histogram() -> None:
    stream = _console()
    event("model_call", model="local/x", route="local", ms=250, outcome="ok")
    event("model_call", model="local/x", route="local", ms=750, outcome="ok")
    stop_metrics()
    points = _points(stream)
    assert [(p["attributes"], p["value"]) for p in points["refgap.model_call"]] == [
        ({"model": "local/x", "outcome": "ok"}, 2)
    ]
    assert [(p["count"], p["sum"]) for p in points["refgap.model_call.ms"]] == [(2, 1000)]


def test_an_event_off_the_table_gives_no_metric() -> None:
    stream = _console()
    event("check_done", result="ok")
    stop_metrics()
    assert set(_points(stream)) <= {"refgap.model_call", "refgap.model_call.ms", "refgap.app_start"}
    assert "check_done" not in stream.getvalue()


def test_a_label_with_free_text_raises_and_counts_nothing() -> None:
    stream = _console()
    with pytest.raises(LogFieldError):
        event("app_start", model="Question: stable angina?")
    stop_metrics()
    assert "angina" not in stream.getvalue()
    assert "refgap.app_start" not in _points(stream)


def test_no_mode_gives_no_meter_and_no_output() -> None:
    assert setup_metrics("", TABLE) is None
    event("model_call", model="local/x", ms=1, outcome="ok")


def test_unknown_mode_is_refused() -> None:
    with pytest.raises(BadMetricsMode) as error:
        setup_metrics("otlp", TABLE)
    assert error.value.code == "bad_metrics_mode"
