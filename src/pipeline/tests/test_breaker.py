import io
import json
import time
from dataclasses import dataclass, field

import pytest

from config import ModelEntry, Route, Settings, breaker_policy, load_models, resolve
from config.files import load_prompt, load_rules
from gateway import ModelClient
from kernel.fakes import FixedClock
from observe import setup_logging
from pipeline import Deps, run_check
from pipeline.tests.test_pipeline import BUNDLE
from pipeline.tests.test_retry import FlakyFactory
from pipeline.wiring import breaker_event
from resilience import Breakers, State

pytestmark = pytest.mark.req("R-M9")

LIMIT_S = 30.0
MODEL = "local/gemma4:e4b-mlx"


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


@dataclass
class Broken:
    host: str
    calls: list[str]

    def complete(self, text: str, timeout_s: float) -> str:
        self.calls.append(text)
        raise TypeError("bad code")


@dataclass
class BrokenFactory:
    calls: list[str] = field(default_factory=list)

    def __call__(self, name: str, entry: ModelEntry, route: Route) -> ModelClient:
        return Broken(route.host, self.calls)


def test_outcome_a_code_fault_gives_model_error_at_once_and_the_breaker_stays_closed() -> None:
    clock = FixedClock()
    breakers = Breakers(breaker_policy(load_models()), clock)
    config = load_models()
    rules, prompt, run = load_rules(), load_prompt(), resolve(config, Settings())
    deps = Deps(
        BrokenFactory(), config, rules, prompt, run, time_limit_s=LIMIT_S, clock=clock, timer=clock, breakers=breakers
    )
    started = time.monotonic()
    results = [run_check(BUNDLE, deps) for _ in range(breaker_policy(config).faults + 1)]
    assert time.monotonic() - started < LIMIT_S / 2
    assert {(r.failure, r.route, r.output.degraded) for r in results} == {("model_error", "rules_only", True)}
    assert breakers.get(run.model).state is State.CLOSED


def _down() -> str:
    raise ConnectionError("down")


def test_outcome_a_late_success_keeps_the_breaker_open_and_the_warning_log_tells_the_open() -> None:
    stream = io.StringIO()
    setup_logging("warning", stream)
    policy = breaker_policy(load_models())
    breakers = Breakers(policy, FixedClock(), breaker_event)

    def slow() -> str:
        for _ in range(policy.faults):
            with pytest.raises(ConnectionError):
                breakers.call(MODEL, _down, lambda error: True)
        return "late"

    breakers.call(MODEL, slow, lambda error: True)
    lines = [json.loads(line) for line in stream.getvalue().splitlines()]
    assert breakers.get(MODEL).state is State.OPEN
    assert lines == [{"ts": lines[0]["ts"], "level": "warning", "event": "breaker_open", "model": MODEL}]
