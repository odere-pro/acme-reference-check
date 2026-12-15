import io
import json
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from api import ApiAuthMissing, create_app
from api.care import BadCareTable
from api.tests.test_api import ENV, MODELS, SYNTHETIC, FakeFactory, answer_missing, audit_lines
from kernel.fakes import FixedClock
from observe import setup_logging
from secure.tests.test_token import AUDIENCE, ISSUER, NOW, SUBJECT, bearer, jwks, token

pytestmark = pytest.mark.req("R-M10")

FHIR = {"content-type": "application/fhir+json"}


def oidc_env(tmp_path: Path) -> dict[str, str]:
    path = tmp_path / "jwks.json"
    path.write_text(json.dumps(jwks()))
    base = {key: value for key, value in ENV.items() if not key.startswith("REFGAP_")}
    return {**base, "REFGAP_OIDC_ISSUER": ISSUER, "REFGAP_OIDC_AUDIENCE": AUDIENCE, "REFGAP_OIDC_JWKS": str(path)}


def send(
    tmp_path: Path, headers: dict[str, str], bundle: str = "bundle-08.json", prompts: list[str] | None = None
) -> Any:
    seen = [] if prompts is None else prompts

    def reply(prompt: str) -> str:
        seen.append(prompt)
        return answer_missing(prompt)

    factory = FakeFactory(reply)
    app = create_app(factory, env=oidc_env(tmp_path), models=MODELS, audit=tmp_path / "audit.jsonl", clock=FixedClock())
    seen.clear()
    body = (SYNTHETIC / bundle).read_bytes()
    return TestClient(app, raise_server_exceptions=False).post("/v1/check", content=body, headers={**FHIR, **headers})


def test_outcome_a_good_token_gives_the_check(tmp_path: Path) -> None:
    response = send(tmp_path, bearer(token()))
    assert response.status_code == 200
    assert [(line["result"], line["user"]) for line in audit_lines(tmp_path)] == [("ok", SUBJECT)]


@pytest.mark.parametrize(
    ("value", "reason"),
    [
        (token(exp=int(NOW) - 1), "expired_token"),
        (token(iss="other-test-issuer"), "bad_issuer"),
        (token(aud="other-api"), "bad_audience"),
        (token(key="other"), "bad_signature"),
    ],
)
def test_outcome_a_bad_token_gives_a_coded_401_and_codes_only_in_the_log(
    tmp_path: Path, value: str, reason: str
) -> None:
    stream = io.StringIO()
    setup_logging("info", stream)
    response = send(tmp_path, bearer(value))
    assert response.status_code == 401
    assert response.json() == {"error_code": "unauthorized"}
    assert response.headers["www-authenticate"] == 'Bearer realm="api"'
    assert audit_lines(tmp_path) == []
    events = [json.loads(line) for line in stream.getvalue().splitlines()]
    assert [line["reason"] for line in events if line["event"] == "unauthorized"] == [reason]
    assert value not in stream.getvalue()


def test_outcome_no_token_gives_401(tmp_path: Path) -> None:
    assert send(tmp_path, {}).status_code == 401


@pytest.mark.parametrize("name", ["REFGAP_OIDC_ISSUER", "REFGAP_OIDC_AUDIENCE", "REFGAP_OIDC_JWKS"])
def test_a_missing_sign_on_setting_stops_the_start(tmp_path: Path, name: str) -> None:
    env = {**oidc_env(tmp_path), name: ""}
    with pytest.raises(ApiAuthMissing):
        create_app(FakeFactory(), env=env, models=MODELS, audit=tmp_path / "audit.jsonl")


def test_an_unreadable_key_file_stops_the_start(tmp_path: Path) -> None:
    env = {**oidc_env(tmp_path), "REFGAP_OIDC_JWKS": str(tmp_path / "missing.json")}
    with pytest.raises(ApiAuthMissing):
        create_app(FakeFactory(), env=env, models=MODELS, audit=tmp_path / "audit.jsonl")


@pytest.mark.parametrize(
    ("changes", "bundle"),
    [
        ({}, "bundle-15.json"),
        ({"clinician_id": "clinician-0002"}, "bundle-08.json"),
        ({"clinician_id": None}, "bundle-08.json"),
    ],
)
def test_outcome_a_patient_with_no_care_relationship_gives_403_and_an_audit_line(
    tmp_path: Path, changes: dict[str, Any], bundle: str
) -> None:
    prompts: list[str] = []
    response = send(tmp_path, bearer(token(**changes)), bundle, prompts)
    assert response.status_code == 403
    assert prompts == []
    assert response.json() == {"error_code": "no_care_relationship"}
    lines = audit_lines(tmp_path)
    assert [(line["result"], line["user"], line["n_findings"]) for line in lines] == [
        ("no_care_relationship", SUBJECT, 0)
    ]


def test_outcome_the_feedback_user_is_the_token_subject(tmp_path: Path) -> None:
    feedback = tmp_path / "feedback.jsonl"
    app = create_app(
        FakeFactory(),
        env=oidc_env(tmp_path),
        models=MODELS,
        audit=tmp_path / "audit.jsonl",
        feedback=feedback,
        clock=FixedClock(),
    )
    body = {"request_id": "req-1", "element": "ecg", "action": "accept"}
    response = TestClient(app).post("/v1/feedback", json=body, headers=bearer(token()))
    assert response.status_code == 200
    assert json.loads(feedback.read_text().splitlines()[0])["user"] == SUBJECT


@pytest.mark.parametrize(
    "text",
    [
        "",
        "- a list",
        "claim: ''\nrelationships: {}",
        "claim: c\nrelationships: []",
        "claim: c\nrelationships: {a: [1]}",
    ],
)
def test_a_bad_care_table_stops_the_start(tmp_path: Path, text: str) -> None:
    path = tmp_path / "care.yaml"
    path.write_text(text)
    with pytest.raises(BadCareTable):
        create_app(FakeFactory(), env=oidc_env(tmp_path), models=MODELS, audit=tmp_path / "audit.jsonl", care=path)
    with pytest.raises(BadCareTable):
        create_app(
            FakeFactory(),
            env=oidc_env(tmp_path),
            models=MODELS,
            audit=tmp_path / "a.jsonl",
            care=tmp_path / "missing.yaml",
        )
