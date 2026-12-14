import json
from collections.abc import Callable
from datetime import UTC, datetime

import pytest

from audit.fakes import MemoryAuditSink
from bundle import BadBundle, Referral, load_bundle
from config import Settings, load_models, resolve
from config.files import load_prompt, load_rules
from kernel import CheckState, Code, CodedError
from kernel.fakes import FixedClock
from pipeline import NO_MODEL, RULES_ONLY, Checked, Deps, Output, Versions
from pipeline.service import Outcome, Trail, end_state, run
from pipeline.tests.test_pipeline import BUNDLE, FakeFactory

pytestmark = pytest.mark.req("R-M10")

START = datetime(2026, 1, 5, 9, 0, tzinfo=UTC)
KEY = b"synthetic-test-key"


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


def test_a_bad_bundle_gives_its_code_and_an_error_body() -> None:
    sink = MemoryAuditSink()
    outcome = _run(_raises(BadBundle()), sink)
    assert (outcome.result, json.loads(outcome.text)) == (Code.BAD_BUNDLE, {"error_code": "bad_bundle"})
    assert sink.lines[0].result == Code.BAD_BUNDLE


def test_an_input_fault_writes_bad_bundle_and_keeps_its_reason() -> None:
    sink = MemoryAuditSink()
    outcome = _run(_raises(CodedError(Code.UNSUPPORTED_MEDIA_TYPE, Code.NOT_JSON)), sink)
    assert outcome.body() == {"error_code": "unsupported_media_type", "reason": "not_json"}
    assert sink.lines[0].result == Code.BAD_BUNDLE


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
