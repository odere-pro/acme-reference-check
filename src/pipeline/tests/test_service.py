import dataclasses
import io
import json
from collections.abc import Callable
from datetime import UTC, datetime

import pytest

from audit import AUDIT_RESULTS, AuditKey
from audit.fakes import MemoryAuditSink
from bundle.adapter import BadBundle, load_bundle
from bundle.model import Referral
from config import ModelEntry, Route, Settings, breaker_policy, load_models, resolve
from config.files import load_prompt, load_rules
from gateway import GatewayFailed, ModelClient
from gateway.clients import real_factory
from kernel import MODEL_FAULTS, SETUP_FAULTS, CheckState, Code, CodedError
from kernel.fakes import FixedClock
from observe import setup_logging
from pipeline import NO_MODEL, RULES_ONLY, Checked, Deps, Output, Versions
from pipeline.service import Outcome, Trail, end_state, run
from pipeline.tests.test_pipeline import BUNDLE, FakeFactory
from pipeline.trail import _result
from resilience import Breakers
from rules import Rules

pytestmark = pytest.mark.req("R-M10")

START = datetime(2026, 1, 5, 9, 0, tzinfo=UTC)
KEY = AuditKey(b"synthetic-test-key", "k-test")


def _trail(sink: MemoryAuditSink) -> Trail:
    return Trail(KEY, "test-user", sink, FixedClock(START))


def _deps() -> Deps:
    config = load_models()
    return Deps(FakeFactory(), config, load_rules(), load_prompt(), resolve(config, Settings()))


def _good() -> tuple[Referral, Deps]:
    return load_bundle(BUNDLE), _deps()


def _raises(error: Exception) -> Callable[[], tuple[Referral, Deps]]:
    def prepare() -> tuple[Referral, Deps]:
        raise error

    return prepare


def _run(prepare: Callable[[], tuple[Referral, Deps]], sink: MemoryAuditSink) -> Outcome:
    return run(prepare, _trail(sink), 0.0)


def test_a_check_writes_its_audit_line_and_gives_the_output() -> None:
    sink = MemoryAuditSink()
    outcome = _run(_good, sink)
    assert (outcome.result, sink.lines) == (CheckState.OK, [outcome.line])
    assert Output.model_validate_json(outcome.text).degraded is False


def test_a_failed_audit_write_gives_no_output() -> None:
    outcome = _run(_good, MemoryAuditSink(broken=True))
    assert (outcome.result, outcome.text) == (Code.AUDIT_WRITE_FAILED, "")


@pytest.mark.req("R-M9")
def test_a_failed_audit_write_reaches_the_warning_log() -> None:
    stream = io.StringIO()
    setup_logging("warning", stream)
    _run(_good, MemoryAuditSink(broken=True))
    lines = [json.loads(line) for line in stream.getvalue().splitlines()]
    assert [(line["level"], line["event"]) for line in lines] == [("warning", "audit_write_failed")]


def test_a_bad_bundle_gives_its_code_and_an_error_body() -> None:
    sink = MemoryAuditSink()
    outcome = _run(_raises(BadBundle()), sink)
    assert (outcome.result, json.loads(outcome.text)) == (Code.BAD_BUNDLE, {"error_code": "bad_bundle"})
    assert sink.lines[0].result == Code.BAD_BUNDLE


def test_an_input_fault_writes_bad_bundle_and_keeps_its_reason() -> None:
    sink = MemoryAuditSink()
    outcome = _run(_raises(CodedError(Code.NOT_FHIR_BUNDLE, Code.NOT_JSON)), sink)
    assert outcome.body() == {"error_code": "not_fhir_bundle", "reason": "not_json"}
    assert sink.lines[0].result == Code.BAD_BUNDLE


@pytest.mark.parametrize("code", [Code.UNSUPPORTED_MEDIA_TYPE, Code.BODY_TOO_LARGE])
def test_a_refused_body_writes_its_own_audit_result(code: Code) -> None:
    sink = MemoryAuditSink()
    outcome = _run(_raises(CodedError(code)), sink)
    assert (outcome.result, outcome.body()) == (code, {"error_code": code.value})
    assert sink.lines[0].result == code


def test_an_unexpected_error_gives_internal_error_and_no_output() -> None:
    sink = MemoryAuditSink()
    outcome = _run(_raises(RuntimeError("Synthetic referral text that must not reach the audit line")), sink)
    assert (outcome.result, outcome.text, sink.lines[0].result) == (Code.INTERNAL_ERROR, "", Code.INTERNAL_ERROR)


def _checked(route: str, failure: str | None, degraded: bool) -> Checked:
    output = Output(request_id="r", degraded=degraded, findings=[], versions=Versions(rules="r", prompt="p", model="m"))
    return Checked(output, route, failure, "", "")


@pytest.mark.parametrize(
    ("checked", "state"),
    [
        (_checked("local", None, False), CheckState.OK),
        (_checked(NO_MODEL, None, False), CheckState.EMPTY_TEXT),
        (_checked(RULES_ONLY, Code.TIME_OUT, True), CheckState.DEGRADED),
        (_checked(RULES_ONLY, Code.PII_REFUSED, True), CheckState.REFUSED),
        (_checked(RULES_ONLY, Code.HOST_REFUSED, True), CheckState.REFUSED),
    ],
)
def test_each_check_has_one_end_state(checked: Checked, state: CheckState) -> None:
    assert end_state(checked) == state


class NoKeyFactory:
    def __init__(self) -> None:
        self.made: list[str] = []

    def __call__(self, name: str, entry: ModelEntry, route: Route) -> ModelClient:
        self.made.append(name)
        if route.kind == "openrouter":
            return real_factory({})(name, entry, route)
        return FakeFactory()(name, entry, route)


def test_a_missing_key_at_call_time_gives_key_missing_in_the_audit_line() -> None:
    config = load_models()
    remote = next(name for name, entry in config.models.items() if entry.route == "openrouter")
    factory = NoKeyFactory()
    run_config = resolve(config, Settings(provider="openrouter", model=remote))
    deps = Deps(factory, config, load_rules(), load_prompt(), run_config)
    sink = MemoryAuditSink()
    outcome = _run(lambda: (load_bundle(BUNDLE), deps), sink)
    assert sink.lines[0].result == Code.KEY_MISSING
    assert outcome.result == CheckState.DEGRADED
    assert factory.made == [remote]


def _events(stream: io.StringIO, name: str) -> list[dict[str, object]]:
    return [line for line in map(json.loads, stream.getvalue().splitlines()) if line["event"] == name]


def test_an_unexpected_error_logs_its_type_and_never_its_message() -> None:
    stream = io.StringIO()
    setup_logging("info", stream)
    _run(_raises(KeyError("Synthetic referral text")), MemoryAuditSink())
    found = _events(stream, "check_error")
    assert [(line["level"], line["error_type"]) for line in found] == [("error", "KeyError")]
    assert "Synthetic" not in stream.getvalue()


class AuthFailed:
    host = "openrouter.ai"

    def complete(self, text: str, timeout_s: float) -> str:
        raise GatewayFailed(Code.MODEL_AUTH_ERROR)


class AuthFactory:
    def __init__(self) -> None:
        self.made: list[str] = []

    def __call__(self, name: str, entry: ModelEntry, route: Route) -> ModelClient:
        self.made.append(name)
        return AuthFailed() if route.kind == "openrouter" else FakeFactory()(name, entry, route)


def test_a_rejected_key_is_not_tried_again_and_is_not_a_breaker_fault() -> None:
    config = load_models()
    remote = next(name for name, entry in config.models.items() if entry.route == "openrouter")
    factory = AuthFactory()
    breakers = Breakers(breaker_policy(config), FixedClock(START))
    run_config = resolve(config, Settings(provider="openrouter", model=remote))
    deps = Deps(factory, config, load_rules(), load_prompt(), run_config, breakers=breakers)
    sink = MemoryAuditSink()
    runs = breaker_policy(config).faults + 1
    for _ in range(runs):
        _run(lambda: (load_bundle(BUNDLE), deps), sink)
    assert [line.result for line in sink.lines] == [Code.MODEL_AUTH_ERROR] * runs
    assert factory.made == [remote] * runs


def _bad_version() -> tuple[Referral, Deps]:
    deps = _deps()
    checklist = deps.rules.checklist.model_copy(update={"version": "cardiology v2"})
    return load_bundle(BUNDLE), dataclasses.replace(deps, rules=Rules(checklist))


def test_an_audit_field_that_is_not_a_token_gives_its_code_and_one_failure_line() -> None:
    sink = MemoryAuditSink()
    outcome = _run(_bad_version, sink)
    assert (outcome.result, outcome.text) == (Code.AUDIT_BAD_FIELD, "")
    assert [line.result for line in sink.lines] == [Code.INTERNAL_ERROR]


def test_each_model_fault_and_setup_fault_is_an_audit_result_that_the_trail_keeps() -> None:
    faults = MODEL_FAULTS | SETUP_FAULTS
    assert faults <= AUDIT_RESULTS
    assert {code for code in faults if _result(code) != code} == set()


def test_outcome_a_check_that_stops_half_way_still_writes_its_audit_line() -> None:
    def stops() -> tuple[Referral, Deps]:
        raise KeyboardInterrupt

    sink = MemoryAuditSink()
    with pytest.raises(KeyboardInterrupt):
        _run(stops, sink)
    assert [line.result for line in sink.lines] == [Code.INTERNAL_ERROR]
