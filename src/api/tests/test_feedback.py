import json
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from api import create_app
from api.tests.test_api import CREDENTIAL, ENV, MODELS, FakeFactory, audit_lines
from audit import TOKEN_RE
from kernel.fakes import FixedClock

pytestmark = pytest.mark.req("R-S1")

GOOD = {"request_id": "3f2a9c0d1e4b4a7f8c6d5e4f3a2b1c0d", "element": "ecg", "action": "dismiss"}


def _client(tmp_path: Path, feedback: Path | None = None) -> TestClient:
    app = create_app(
        FakeFactory(),
        env=ENV,
        models=MODELS,
        audit=tmp_path / "audit.jsonl",
        feedback=feedback or tmp_path / "feedback.jsonl",
        timer=FixedClock(),
        clock=FixedClock(),
    )
    return TestClient(app, raise_server_exceptions=False, headers=CREDENTIAL)


def _lines(tmp_path: Path) -> list[dict[str, Any]]:
    path = tmp_path / "feedback.jsonl"
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []


def test_outcome_an_unknown_action_gives_422_and_writes_no_line(tmp_path: Path) -> None:
    response = _client(tmp_path).post("/v1/feedback", json={**GOOD, "action": "ignore"})
    assert (response.status_code, response.json()) == (422, {"error_code": "bad_request"})
    assert _lines(tmp_path) == []


@pytest.mark.parametrize("action", ["dismiss", "send_anyway", "accept"])
def test_outcome_a_good_call_writes_one_line_of_tokens_only(tmp_path: Path, action: str) -> None:
    response = _client(tmp_path).post("/v1/feedback", json={**GOOD, "action": action})
    assert (response.status_code, response.json()) == (200, {"status": "ok"})
    [line] = _lines(tmp_path)
    assert set(line) == {"ts", "request_id", "user", "element", "action"}
    assert (line["request_id"], line["element"], line["action"]) == (GOOD["request_id"], "ecg", action)
    assert all(TOKEN_RE.fullmatch(value) for key, value in line.items() if key != "ts")
    assert audit_lines(tmp_path) == []


@pytest.mark.parametrize(
    "change",
    [
        {"request_id": "The patient has chest pain"},
        {"request_id": ""},
        {"element": "ecg normal"},
        {"element": "not_an_element"},
        {"note": "free text"},
        {"action": 1},
    ],
)
def test_a_field_that_is_not_a_token_or_not_on_the_list_is_refused(tmp_path: Path, change: dict[str, Any]) -> None:
    response = _client(tmp_path).post("/v1/feedback", json={**GOOD, **change})
    assert (response.status_code, response.json()) == (422, {"error_code": "bad_request"})
    assert _lines(tmp_path) == []


def test_a_missing_field_is_refused(tmp_path: Path) -> None:
    body = {key: value for key, value in GOOD.items() if key != "element"}
    assert _client(tmp_path).post("/v1/feedback", json=body).status_code == 422


def test_feedback_needs_the_credential(tmp_path: Path) -> None:
    client = _client(tmp_path)
    response = client.post("/v1/feedback", json=GOOD, headers={"authorization": ""})
    assert response.status_code == 401
    assert _lines(tmp_path) == []


def test_a_failed_write_gives_503_with_a_code_only(tmp_path: Path) -> None:
    blocked = tmp_path / "blocked"
    blocked.write_text("", encoding="utf-8")
    response = _client(tmp_path, blocked / "feedback.jsonl").post("/v1/feedback", json=GOOD)
    assert (response.status_code, response.json()) == (503, {"error_code": "feedback_write_failed"})
