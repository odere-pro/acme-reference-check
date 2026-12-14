import io
import json
from dataclasses import dataclass, field
from pathlib import Path

import pytest

from config import ModelEntry, ModelsConfig, Route, Settings, load_models, resolve, retry_policy
from config.files import load_prompt, load_rules
from gateway import ModelClient
from kernel.fakes import FixedClock
from observe import setup_logging
from pipeline import Deps, run_check
from pipeline.tests.test_pipeline import BUNDLE, Fake
from resilience import backoff

pytestmark = pytest.mark.req("R-M9")

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
REMOTE = "openrouter/gpt-6.2-sol"


@dataclass
class Flaky:
    host: str
    fails: int
    calls: list[str]

    def complete(self, text: str, timeout_s: float) -> str:
        self.calls.append(text)
        if len(self.calls) <= self.fails:
            raise ConnectionError("fake model down")
        return Fake(self.host).complete(text, timeout_s)


@dataclass
class FlakyFactory:
    fails: int
    calls: list[str] = field(default_factory=list)

    def __call__(self, name: str, entry: ModelEntry, route: Route) -> ModelClient:
        return Flaky(route.host, self.fails, self.calls)


def _check(factory: FlakyFactory, limit_s: float = 10.0) -> tuple[bool, list[dict[str, object]], FixedClock]:
    stream = io.StringIO()
    setup_logging("info", stream)
    clock = FixedClock()
    config = load_models()
    deps = Deps(
        factory,
        config,
        load_rules(),
        load_prompt(),
        resolve(config, Settings()),
        time_limit_s=limit_s,
        clock=clock,
    )
    checked = run_check(BUNDLE, deps)
    retries = [line for line in map(json.loads, stream.getvalue().splitlines()) if line["event"] == "model_retry"]
    return checked.output.degraded, retries, clock


def test_outcome_a_model_that_fails_once_then_answers_gives_a_normal_result() -> None:
    factory = FlakyFactory(fails=1)
    degraded, retries, clock = _check(factory)
    wait_s = backoff(retry_policy(load_models()), 1)
    assert (degraded, len(factory.calls), len(retries)) == (False, 2, 1)
    assert {k: retries[0][k] for k in ("reason", "retry", "wait_ms")} == {
        "reason": "model_error",
        "retry": 1,
        "wait_ms": round(wait_s * 1000),
    }
    assert clock.monotonic() == pytest.approx(wait_s)


def test_outcome_a_model_that_stays_down_gives_a_degraded_result_inside_the_limit() -> None:
    factory = FlakyFactory(fails=99)
    degraded, retries, clock = _check(factory)
    policy = retry_policy(load_models())
    assert (degraded, len(factory.calls), len(retries)) == (True, policy.tries, policy.tries - 1)
    assert clock.monotonic() == pytest.approx(sum(backoff(policy, n) for n in range(1, policy.tries)))
    assert clock.monotonic() <= 10.0


def test_outcome_a_wait_that_leaves_no_time_stops_the_retries() -> None:
    factory = FlakyFactory(fails=99)
    degraded, retries, clock = _check(factory, limit_s=0.5)
    assert (degraded, len(factory.calls), retries, clock.monotonic()) == (True, 1, [], 0.0)


def test_outcome_a_time_out_gets_no_retry() -> None:
    factory = FlakyFactory(fails=0)
    degraded, retries, _clock = _check(factory, limit_s=0.0)
    assert (degraded, factory.calls, retries) == (True, [], [])


def _ten_tries(tmp_path: Path) -> ModelsConfig:
    text = (ROOT / "models.yaml").read_text(encoding="utf-8")
    line = next(line for line in text.splitlines() if line.strip().startswith("retry:"))
    path = tmp_path / "models.yaml"
    path.write_text(text.replace(line, "  retry: { tries: 10, base_s: 1, factor: 1, cap_s: 1, min_try_s: 0 }"))
    return load_models(path)


def test_outcome_one_clock_keeps_each_wait_of_the_fallback_chain_inside_the_limit(tmp_path: Path) -> None:
    clock = FixedClock()
    config = _ten_tries(tmp_path)
    run = resolve(config, Settings(provider="openrouter", model=REMOTE))
    deps = Deps(FlakyFactory(fails=999), config, load_rules(), load_prompt(), run, clock=clock)
    checked = run_check(BUNDLE, deps)
    assert checked.output.degraded
    assert len(clock.sleeps) > 1
    assert sum(clock.sleeps) <= 10.0
