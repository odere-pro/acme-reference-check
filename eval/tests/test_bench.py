import json
from dataclasses import dataclass, field
from pathlib import Path

import bench
import pytest
from evaltask.stamp import code_hash

from config import ModelEntry, Route
from gateway import ModelClient
from kernel.fakes import FixedClock

pytestmark = pytest.mark.eval

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
NAMES = ["clinical_question", "current_medication", "ecg", "recent_labs"]
STEP_S = 0.125
RUNS = 20
START_WARM_UP = [0.0]
ROW_KEYS = {
    "date",
    "commit",
    "code_hash",
    "model",
    "runs",
    "errors",
    "degraded",
    "p50_ms",
    "p95_ms",
    "max_ms",
    "target_ms",
    "pass",
}


def answer() -> str:
    return json.dumps({"items": [{"element": name, "status": "missing", "quote": None} for name in NAMES]})


@dataclass
class Slow:
    host: str
    clock: FixedClock
    latencies: list[float]

    def complete(self, text: str, timeout_s: float) -> str:
        self.clock.advance(self.latencies.pop())
        return answer()


@dataclass
class SlowFactory:
    clock: FixedClock
    latencies: list[float] = field(default_factory=lambda: [STEP_S * n for n in range(1, RUNS + 1)] + START_WARM_UP)

    def __call__(self, name: str, entry: ModelEntry, route: Route) -> ModelClient:
        return Slow(route.host, self.clock, self.latencies)


def run(tmp_path: Path, factory: SlowFactory, clock: FixedClock) -> dict[str, object]:
    return bench.run_bench(factory, {}, clock, RUNS, tmp_path, warm=0)


@pytest.mark.req("R-M9")
def test_bench_gives_the_p95_of_the_whole_check_from_server_timing(tmp_path: Path) -> None:
    clock = FixedClock()
    row = run(tmp_path, SlowFactory(clock), clock)
    assert row["p95_ms"] == 2375
    assert row["p50_ms"] == 1250
    assert row["max_ms"] == 2500
    assert (row["runs"], row["errors"], row["degraded"]) == (RUNS, 0, 0)
    assert row["pass"] is False
    assert bench.exit_code(row) == 1


@pytest.mark.req("R-M9")
def test_bench_writes_one_row_with_the_code_hash_and_no_text(tmp_path: Path) -> None:
    clock = FixedClock()
    run(tmp_path, SlowFactory(clock, [STEP_S] * RUNS + START_WARM_UP), clock)
    lines = (tmp_path / "bench.jsonl").read_text(encoding="utf-8").splitlines()
    row = json.loads(lines[0])
    assert len(lines) == 1
    assert set(row) == ROW_KEYS
    assert row["code_hash"] == code_hash(ROOT)
    assert row["date"] == clock.now().isoformat()
    assert (row["p95_ms"], row["pass"]) == (125, True)
    assert bench.exit_code(row) == 0


@pytest.mark.req("R-M9")
def test_p95_takes_the_nearest_rank() -> None:
    assert bench.p95([5, 1, 4, 2, 3]) == 5
    assert bench.p95(list(range(1, 101))) == 95
    assert bench.p95([]) == 0
