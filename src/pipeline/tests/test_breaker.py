import pytest

from config import Settings, breaker_policy, load_models, resolve
from config.files import load_prompt, load_rules
from kernel.fakes import FixedClock
from pipeline import Deps, run_check
from pipeline.tests.test_pipeline import BUNDLE
from pipeline.tests.test_retry import FlakyFactory
from resilience import Breakers

pytestmark = pytest.mark.req("R-M9")


def _deps(factory: FlakyFactory, clock: FixedClock, breakers: Breakers | None) -> Deps:
    config = load_models()
    rules, prompt, run = load_rules(), load_prompt(), resolve(config, Settings())
    return Deps(factory, config, rules, prompt, run, clock=clock, timer=clock, breakers=breakers)


def _shared(factory: FlakyFactory) -> tuple[Deps, FixedClock]:
    clock = FixedClock()
    return _deps(factory, clock, Breakers(breaker_policy(load_models()), clock)), clock


def test_outcome_after_n_faults_the_next_check_skips_the_model_with_circuit_open() -> None:
    factory = FlakyFactory(fails=99)
    deps, _clock = _shared(factory)
    first = run_check(BUNDLE, deps)
    calls = len(factory.calls)
    second = run_check(BUNDLE, deps)
    assert (first.failure, calls) == ("model_error", breaker_policy(deps.config).faults)
    assert (second.failure, second.route, second.output.degraded) == ("circuit_open", "rules_only", True)
    assert len(factory.calls) == calls


def test_outcome_after_the_cool_down_one_trial_call_runs() -> None:
    factory = FlakyFactory(fails=99)
    deps, clock = _shared(factory)
    run_check(BUNDLE, deps)
    calls = len(factory.calls)
    clock.sleep(breaker_policy(deps.config).cool_s)
    trial = run_check(BUNDLE, deps)
    assert (trial.failure, len(factory.calls)) == ("circuit_open", calls + 1)


def test_outcome_a_good_trial_call_closes_the_breaker() -> None:
    factory = FlakyFactory(fails=3)
    deps, clock = _shared(factory)
    run_check(BUNDLE, deps)
    clock.sleep(breaker_policy(deps.config).cool_s)
    trial = run_check(BUNDLE, deps)
    after = run_check(BUNDLE, deps)
    assert (trial.failure, trial.output.degraded, after.failure) == (None, False, None)


def test_outcome_with_no_shared_breakers_each_check_calls_the_model() -> None:
    factory = FlakyFactory(fails=99)
    deps = _deps(factory, FixedClock(), None)
    run_check(BUNDLE, deps)
    second = run_check(BUNDLE, deps)
    assert (second.failure, len(factory.calls)) == ("model_error", 2 * breaker_policy(deps.config).faults)
