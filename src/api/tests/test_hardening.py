import io
import json
from dataclasses import dataclass
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api import create_app
from api.server import BadServerConfig, ServerPolicy, load_server
from api.tests.test_api import CREDENTIAL, ENV, MODELS, SYNTHETIC, Fake, answer_down, answer_missing
from config import ModelEntry, Route
from gateway import ModelClient
from kernel.fakes import FixedClock
from observe import setup_logging

pytestmark = pytest.mark.req("R-M10")

FHIR = {"content-type": "application/fhir+json", **CREDENTIAL}


@dataclass
class Flaky:
    down: bool = True
    calls: int = 0

    def __call__(self, name: str, entry: ModelEntry, route: Route) -> ModelClient:
        def reply(text: str) -> str:
            self.calls += 1
            return answer_down(text) if self.down else answer_missing(text)

        return Fake(route.host, reply)


def server_file(tmp_path: Path, **values: int) -> Path:
    path = tmp_path / "server.yaml"
    path.write_text(json.dumps({**vars(ServerPolicy()), **values}))
    return path


def client(tmp_path: Path, factory: Flaky, clock: FixedClock, **values: int) -> TestClient:
    app = create_app(
        factory,
        env=ENV,
        models=MODELS,
        audit=tmp_path / "audit.jsonl",
        clock=clock,
        server=server_file(tmp_path, **values),
    )
    return TestClient(app, raise_server_exceptions=False)


def test_outcome_a_caller_over_the_rate_gets_a_coded_429(tmp_path: Path) -> None:
    stream = io.StringIO()
    setup_logging("info", stream)
    api = client(tmp_path, Flaky(down=False), FixedClock(), burst=2, rate_per_minute=1)
    body = (SYNTHETIC / "bundle-08.json").read_bytes()
    statuses = [api.post("/v1/check", content=body, headers=FHIR).status_code for _ in range(3)]
    assert statuses == [200, 200, 429]
    refused = api.post("/v1/check", content=body, headers=FHIR)
    assert refused.json() == {"error_code": "rate_limited"}
    assert refused.headers["retry-after"] == "60"
    assert api.get("/health").status_code == 200
    events = [json.loads(line) for line in stream.getvalue().splitlines()]
    assert sum(line["event"] == "rate_limited" for line in events) == 2


def test_outcome_ready_warms_the_model_again_at_most_once_per_interval(tmp_path: Path) -> None:
    factory, clock = Flaky(), FixedClock()
    api = client(tmp_path, factory, clock, ready_retry_s=30)
    assert api.get("/ready").status_code == 503
    first = factory.calls
    factory.down = False
    assert api.get("/ready").status_code == 503
    assert factory.calls == first
    clock.advance(30)
    assert api.get("/ready").status_code == 200
    warmed = factory.calls
    clock.advance(60)
    assert api.get("/ready").status_code == 200
    assert factory.calls == warmed


@pytest.mark.parametrize(
    "text", ["", "- 1", "backlog: 0", "backlog: true", "backlog: x", "other: 1", "timeout_keep_alive_s: -1"]
)
def test_a_bad_server_file_is_refused(tmp_path: Path, text: str) -> None:
    path = tmp_path / "server.yaml"
    path.write_text(text)
    with pytest.raises(BadServerConfig):
        load_server(path)


def test_the_server_file_gives_the_uvicorn_limits() -> None:
    assert load_server().uvicorn() == {"timeout_keep_alive": 5, "limit_concurrency": 16, "backlog": 64}
    with pytest.raises(BadServerConfig):
        load_server(Path("missing-server.yaml"))
