import threading
from dataclasses import dataclass, field

import pytest

from config import ModelEntry, Route, Settings, breaker_policy, load_models, resolve
from config.files import load_prompt, load_rules
from gateway import ModelClient
from kernel.fakes import FixedClock
from pipeline import Deps, run_check
from pipeline.tests.test_pipeline import BUNDLE, Fake
from resilience import Breakers, LimitPolicy, Slots
from resilience.limit import THREAD_NAME

pytestmark = pytest.mark.req("R-M9")

CAP = 2
SHORT_S = 0.05


@dataclass
class Blocked:
    host: str
    gate: threading.Event

    def complete(self, text: str, timeout_s: float) -> str:
        self.gate.wait()
        return Fake(self.host).complete(text, timeout_s)


@dataclass
class BlockedFactory:
    gate: threading.Event = field(default_factory=threading.Event)

    def __call__(self, name: str, entry: ModelEntry, route: Route) -> ModelClient:
        return Blocked(route.host, self.gate)


def _model_threads(before: frozenset[threading.Thread] = frozenset()) -> list[threading.Thread]:
    return [thread for thread in threading.enumerate() if thread.name == THREAD_NAME and thread not in before]


def test_outcome_over_the_thread_cap_a_check_gives_a_degraded_result_at_once() -> None:
    factory = BlockedFactory()
    clock = FixedClock()
    config = load_models()
    deps = Deps(
        factory,
        config,
        load_rules(),
        load_prompt(),
        resolve(config, Settings()),
        time_limit_s=SHORT_S,
        clock=clock,
        timer=clock,
        breakers=Breakers(breaker_policy(config), clock),
        slots=Slots(LimitPolicy(threads=CAP)),
    )
    before = frozenset(_model_threads())
    results = [run_check(BUNDLE, deps) for _ in range(CAP + 1)]
    live = len(_model_threads(before))
    factory.gate.set()
    for thread in _model_threads(before):
        thread.join()
    assert [r.failure for r in results] == ["time_out", "time_out", "model_busy"]
    assert (results[-1].route, results[-1].output.degraded, live) == ("rules_only", True, CAP)
