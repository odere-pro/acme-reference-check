import io
import json
from dataclasses import dataclass, field
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api import create_app
from api.tests.test_api import CREDENTIAL, ENV, MODELS, SYNTHETIC, Fake, answer_down, answer_missing, audit_lines
from config import ModelEntry, Route
from gateway import ModelClient
from kernel.fakes import FixedClock
from observe import setup_logging

pytestmark = pytest.mark.req("R-M9")


@dataclass
class Counting:
    fails: bool = False
    texts: list[str] = field(default_factory=list)

    def __call__(self, name: str, entry: ModelEntry, route: Route) -> ModelClient:
        reply = answer_down if self.fails else answer_missing

        def record(text: str) -> str:
            self.texts.append(text)
            return reply(text)

        return Fake(route.host, record)


def _client(tmp_path: Path, factory: Counting, env: dict[str, str] | None = None) -> TestClient:
    app = create_app(
        factory, env={**ENV, **(env or {})}, models=MODELS, audit=tmp_path / "audit.jsonl", timer=FixedClock()
    )
    return TestClient(app, raise_server_exceptions=False)


def test_outcome_a_failing_model_at_start_gives_503_model_not_ready(tmp_path: Path) -> None:
    response = _client(tmp_path, Counting(fails=True)).get("/ready")
    assert (response.status_code, response.json()) == (503, {"error_code": "model_not_ready"})


def test_outcome_a_good_model_at_start_gives_200(tmp_path: Path) -> None:
    response = _client(tmp_path, Counting()).get("/ready")
    assert (response.status_code, response.json()) == (200, {"status": "ok"})


def test_health_stays_200_when_the_model_is_not_ready(tmp_path: Path) -> None:
    response = _client(tmp_path, Counting(fails=True)).get("/health")
    assert (response.status_code, response.json()) == (200, {"status": "ok"})


def test_the_warm_up_calls_the_model_once_and_writes_no_audit_line(tmp_path: Path) -> None:
    factory = Counting()
    client = _client(tmp_path, factory)
    client.get("/ready")
    client.get("/ready")
    assert len(factory.texts) == 1
    assert "Synthetic" in factory.texts[0]
    assert audit_lines(tmp_path) == []


def test_the_warm_up_writes_one_event_with_codes_only(tmp_path: Path) -> None:
    stream = io.StringIO()
    setup_logging("info", stream)
    _client(tmp_path, Counting(fails=True))
    events = [json.loads(line) for line in stream.getvalue().splitlines()]
    warm = [e for e in events if e["event"] == "warm_up"]
    assert [(e["model"], e["outcome"]) for e in warm] == [("local/gemma4:e4b-mlx", "model_error")]


def test_ready_needs_no_credential(tmp_path: Path) -> None:
    assert _client(tmp_path, Counting()).get("/ready").status_code == 200


def test_with_the_model_off_there_is_no_warm_up_and_ready_gives_200(tmp_path: Path) -> None:
    factory = Counting(fails=True)
    response = _client(tmp_path, factory, {"REFGAP_MODEL_OFF": "1"}).get("/ready")
    assert (response.status_code, factory.texts) == (200, [])


@dataclass
class DownAfterWarmUp(Counting):
    def __call__(self, name: str, entry: ModelEntry, route: Route) -> ModelClient:
        self.fails = bool(self.texts)
        return super().__call__(name, entry, route)


def test_outcome_an_open_breaker_after_start_gives_503(tmp_path: Path) -> None:
    client = _client(tmp_path, DownAfterWarmUp())
    assert client.get("/ready").status_code == 200
    body = (SYNTHETIC / "bundle-08.json").read_bytes()
    client.post("/v1/check", content=body, headers={**CREDENTIAL, "content-type": "application/fhir+json"})
    response = client.get("/ready")
    assert (response.status_code, response.json()) == (503, {"error_code": "model_not_ready"})
