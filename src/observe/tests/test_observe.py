import io
import json

import pytest

from observe import BadLogLevel, BadTraceMode, LogFieldError, event, setup_logging, setup_tracing

pytestmark = pytest.mark.req("R-M10")


def test_log_line_is_one_json_object_with_codes() -> None:
    stream = io.StringIO()
    setup_logging({"REFGAP_LOG_LEVEL": "info"}, stream)
    event("check_done", request_id="sr-001", degraded=False, n_findings=4)
    line = json.loads(stream.getvalue())
    assert {k: v for k, v in line.items() if k != "ts"} == {
        "level": "info",
        "event": "check_done",
        "request_id": "sr-001",
        "degraded": False,
        "n_findings": 4,
    }
    assert line["ts"].endswith("Z")


def test_free_text_in_a_log_field_is_refused() -> None:
    with pytest.raises(LogFieldError) as error:
        event("check_done", note="Question: stable angina?")
    assert error.value.field == "note"


def test_level_filters_debug_lines() -> None:
    stream = io.StringIO()
    setup_logging({"REFGAP_LOG_LEVEL": "warning"}, stream)
    event("model_call", model="local/x")
    assert stream.getvalue() == ""


def test_bad_log_level_is_refused() -> None:
    with pytest.raises(BadLogLevel):
        setup_logging({"REFGAP_LOG_LEVEL": "loud"}, io.StringIO())


def test_no_trace_mode_gives_no_provider() -> None:
    assert setup_tracing({}) is None


def test_unknown_trace_mode_is_refused() -> None:
    with pytest.raises(BadTraceMode):
        setup_tracing({"REFGAP_TRACE": "otlp"})


def test_console_trace_prints_a_span() -> None:
    stream = io.StringIO()
    provider = setup_tracing({"REFGAP_TRACE": "console"}, stream)
    assert provider is not None
    with provider.get_tracer("t").start_as_current_span("model_step"):
        pass
    assert '"name": "model_step"' in stream.getvalue()
