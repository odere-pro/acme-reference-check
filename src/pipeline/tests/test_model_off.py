import pytest

from audit import AuditKey
from audit.fakes import MemoryAuditSink
from bundle.adapter import load_bundle
from config import Settings, load_models, resolve
from config.files import load_prompt, load_rules
from kernel import CheckState, Code
from kernel.fakes import FixedClock
from pipeline import RULES_ONLY, Deps, run_check
from pipeline.service import Trail, run
from pipeline.tests.test_pipeline import BUNDLE
from pipeline.tests.test_retry import FlakyFactory

pytestmark = pytest.mark.req("R-M9")


def _deps(factory: FlakyFactory, model_off: bool) -> Deps:
    config = load_models()
    run_config = resolve(config, Settings())
    return Deps(factory, config, load_rules(), load_prompt(), run_config, model_off=model_off)


def test_outcome_with_the_flag_on_the_model_gets_no_call_and_the_result_is_rules_only() -> None:
    factory = FlakyFactory(fails=0)
    checked = run_check(BUNDLE, _deps(factory, model_off=True))
    assert factory.calls == []
    assert (checked.output.degraded, checked.route, checked.failure) == (True, RULES_ONLY, Code.MODEL_OFF)
    assert [f.element for f in checked.output.findings if f.source == "ai"] == []


def test_outcome_with_the_flag_on_the_audit_line_has_the_result_model_off() -> None:
    sink = MemoryAuditSink()
    clock = FixedClock()
    deps = _deps(FlakyFactory(fails=0), model_off=True)
    outcome = run(lambda: (load_bundle(BUNDLE), deps), Trail(AuditKey(b"k", "k-test"), "u", sink, clock), 0.0)
    assert outcome.result is CheckState.DEGRADED
    assert [(line.result, line.route, line.degraded) for line in sink.lines] == [("model_off", RULES_ONLY, True)]


def test_outcome_with_the_flag_off_the_model_gets_its_call() -> None:
    factory = FlakyFactory(fails=0)
    checked = run_check(BUNDLE, _deps(factory, model_off=False))
    assert (len(factory.calls), checked.failure, checked.output.degraded) == (1, None, False)


@pytest.mark.parametrize(("value", "off"), [("1", True), ("true", True), ("ON", True), ("", False), ("0", False)])
def test_settings_read_the_model_off_flag(value: str, off: bool) -> None:
    assert Settings.from_env({"REFGAP_MODEL_OFF": value}).model_off is off
