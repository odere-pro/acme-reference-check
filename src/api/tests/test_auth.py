import base64
import io
import json
from pathlib import Path
from typing import Any

import pytest
import uvicorn
from fastapi.testclient import TestClient

import api.main
from api import ApiAuthMissing, create_app
from api.tests.test_api import API_PASSWORD, API_USER, ENV, MODELS, SYNTHETIC, FakeFactory, audit_lines
from kernel.fakes import FixedClock
from observe import setup_logging, setup_metrics, stop_metrics
from observe.tests.test_metrics import _points
from pipeline.service import METRICS_TABLE

pytestmark = pytest.mark.req("R-M10")

FHIR = {"content-type": "application/fhir+json"}


def basic(user: str, password: str) -> dict[str, str]:
    return {"authorization": "Basic " + base64.b64encode(f"{user}:{password}".encode()).decode()}


def api_client(tmp_path: Path) -> TestClient:
    env = {**ENV, "REFGAP_API_DOCS": "on"}
    app = create_app(FakeFactory(), env=env, models=MODELS, audit=tmp_path / "audit.jsonl", clock=FixedClock())
    return TestClient(app, raise_server_exceptions=False)


def send(tmp_path: Path, headers: dict[str, str]) -> Any:
    body = (SYNTHETIC / "bundle-08.json").read_bytes()
    return api_client(tmp_path).post("/v1/check", content=body, headers={**FHIR, **headers})


def test_outcome_no_header_gives_401_and_no_audit_line(tmp_path: Path) -> None:
    response = send(tmp_path, {})
    assert response.status_code == 401
    assert response.json() == {"error_code": "unauthorized"}
    assert response.headers["www-authenticate"] == 'Basic realm="api"'
    assert audit_lines(tmp_path) == []


def test_outcome_wrong_password_gives_401_and_no_audit_line(tmp_path: Path) -> None:
    response = send(tmp_path, basic(API_USER, "wrong-password"))
    assert response.status_code == 401
    assert response.json() == {"error_code": "unauthorized"}
    assert audit_lines(tmp_path) == []


def test_outcome_the_right_credential_gives_the_check(tmp_path: Path) -> None:
    response = send(tmp_path, basic(API_USER, API_PASSWORD))
    assert response.status_code == 200
    assert [line["result"] for line in audit_lines(tmp_path)] == ["ok"]


def test_a_refusal_writes_one_log_event_with_no_credential(tmp_path: Path) -> None:
    stream = io.StringIO()
    setup_logging("info", stream)
    send(tmp_path, basic(API_USER, "wrong-password"))
    lines = [json.loads(line) for line in stream.getvalue().splitlines()]
    refused = [line for line in lines if line["event"] == "unauthorized"]
    assert len(refused) == 1
    assert refused[0]["reason"] == "bad_credential"
    assert "wrong-password" not in stream.getvalue()
    assert API_USER not in stream.getvalue()


def test_health_stays_open_and_the_docs_need_the_credential(tmp_path: Path) -> None:
    api = api_client(tmp_path)
    assert api.get("/health").status_code == 200
    assert api.get("/docs").status_code == 401
    assert api.get("/openapi.json").status_code == 401
    assert api.get("/docs", headers=basic(API_USER, API_PASSWORD)).status_code == 200


@pytest.mark.parametrize("name", ["REFGAP_API_USER", "REFGAP_API_PASSWORD"])
@pytest.mark.parametrize("value", [None, "", "  "])
def test_a_missing_credential_stops_the_app_build(tmp_path: Path, name: str, value: str | None) -> None:
    env = {key: item for key, item in ENV.items() if key != name}
    if value is not None:
        env[name] = value
    with pytest.raises(ApiAuthMissing) as error:
        create_app(FakeFactory(), env=env, models=MODELS, audit=tmp_path / "audit.jsonl")
    assert error.value.code == "api_auth_missing"


def test_outcome_a_missing_credential_stops_the_start_with_exit_2(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("AUDIT_HMAC_KEY", ENV["AUDIT_HMAC_KEY"])
    monkeypatch.setenv("AUDIT_HMAC_KEY_ID", ENV["AUDIT_HMAC_KEY_ID"])
    monkeypatch.setenv("REFGAP_API_USER", API_USER)
    monkeypatch.delenv("REFGAP_API_PASSWORD", raising=False)
    monkeypatch.setattr(uvicorn, "run", lambda app, **kwargs: pytest.fail("the server started"))
    with pytest.raises(SystemExit) as stopped:
        api.main.main()
    assert stopped.value.code == 2
    assert capsys.readouterr().err.startswith("api_auth_missing: ")


def test_the_401_body_is_json_with_a_code_only(tmp_path: Path) -> None:
    response = send(tmp_path, {})
    assert json.loads(response.content) == {"error_code": "unauthorized"}


def test_a_refusal_adds_one_to_the_unauthorized_counter(tmp_path: Path) -> None:
    api = api_client(tmp_path)
    stream = io.StringIO()
    setup_metrics("console", METRICS_TABLE, stream)
    api.post("/v1/check", content=b"{}", headers=FHIR)
    stop_metrics()
    points = _points(stream)["refgap.unauthorized"]
    assert [(p["attributes"], p["value"]) for p in points] == [({"reason": "no_credential"}, 1)]
