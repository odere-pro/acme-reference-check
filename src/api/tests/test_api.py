import base64
import io
import json
import re
import threading
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest
import uvicorn
from fastapi.testclient import TestClient

import api.main
from api import MAX_BODY_BYTES, ApiAuthMissing, RemoteRouteRefused, create_app
from audit import AUDIT_FIELDS, AuditKeyMissing
from cli import main as cli_main
from config import ConfigError, ModelEntry, Route
from gateway import ModelClient
from kernel.fakes import FixedClock
from observe import setup_logging
from pipeline import Output
from pipeline.wiring import WARM_UP_TEXT

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
SYNTHETIC = ROOT / "data" / "synthetic"
MODELS = ROOT / "models.yaml"
PRODUCTION = ROOT / "models.production.yaml"
KEY = "test-key-not-a-secret"
API_USER = "demo-user"
API_PASSWORD = "test-password-not-a-secret"
ENV = {
    "AUDIT_HMAC_KEY": KEY,
    "AUDIT_HMAC_KEY_ID": "k-test",
    "REFGAP_AUTH_MODE": "basic",
    "REFGAP_API_USER": API_USER,
    "REFGAP_API_PASSWORD": API_PASSWORD,
}
CREDENTIAL = {"authorization": "Basic " + base64.b64encode(f"{API_USER}:{API_PASSWORD}".encode()).decode()}
FHIR = "application/fhir+json"
PRODUCT_LABELS = {"cardiology"}
NAMES = ["clinical_question", "current_medication", "ecg", "recent_labs"]


def answer_missing(prompt: str) -> str:
    return json.dumps({"items": [{"element": name, "status": "missing", "quote": None} for name in NAMES]})


def answer_down(prompt: str) -> str:
    raise RuntimeError("down")


@dataclass
class Fake:
    host: str
    reply: Callable[[str], str]

    def complete(self, text: str, timeout_s: float) -> str:
        return self.reply(text)


@dataclass
class FakeFactory:
    reply: Callable[[str], str] = answer_missing

    def __call__(self, name: str, entry: ModelEntry, route: Route) -> ModelClient:
        return Fake(route.host, self.reply)


@dataclass
class HostLog:
    hosts: list[str]

    def __call__(self, name: str, entry: ModelEntry, route: Route) -> ModelClient:
        self.hosts.append(route.host)
        return Fake(route.host, answer_missing)


def with_remote_default(source: Path, target: Path) -> None:
    text = source.read_text(encoding="utf-8")
    default = re.search(r"default_model: (local/\S+)", text)
    assert default is not None
    target.write_text(text.replace(default.group(0), "default_model: openrouter/gemini-3.8-flash", 1), encoding="utf-8")


class BrokenFactory:
    def __call__(self, name: str, entry: ModelEntry, route: Route) -> ModelClient:
        raise KeyError(name)


def client(tmp_path: Path, factory: Any = None) -> TestClient:
    app = create_app(
        factory or FakeFactory(), env=ENV, models=MODELS, audit=tmp_path / "audit.jsonl", clock=FixedClock()
    )
    return TestClient(app, raise_server_exceptions=False, headers=CREDENTIAL)


def raw(number: int) -> str:
    return (SYNTHETIC / f"bundle-{number:02d}.json").read_text(encoding="utf-8")


def data(number: int) -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads(raw(number))
    return loaded


def post(api: TestClient, body: str | bytes, media: str = FHIR) -> Any:
    content = body.encode("utf-8") if isinstance(body, str) else body
    return api.post("/v1/check", content=content, headers={"content-type": media})


def audit_lines(tmp_path: Path) -> list[dict[str, Any]]:
    path = tmp_path / "audit.jsonl"
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []


def without(kind: str) -> str:
    bundle = data(8)
    return json.dumps({**bundle, "entry": [e for e in bundle["entry"] if e["resource"]["resourceType"] != kind]})


def twice(kind: str) -> str:
    bundle = data(8)
    extra = [e for e in bundle["entry"] if e["resource"]["resourceType"] == kind]
    return json.dumps({**bundle, "entry": bundle["entry"] + extra})


def no_authored_on() -> str:
    bundle = data(8)
    for entry in bundle["entry"]:
        entry["resource"].pop("authoredOn", None)
    return json.dumps(bundle)


def bad_date() -> str:
    bundle = data(8)
    bundle["entry"][0]["resource"]["authoredOn"] = "not a date"
    return json.dumps(bundle)


def referral_words() -> set[str]:
    request = next(e["resource"] for e in data(8)["entry"] if e["resource"]["resourceType"] == "ServiceRequest")
    text = " ".join(note["text"] for note in request["note"])
    return {word for word in re.findall(r"[A-Za-z]{6,}", text)} - PRODUCT_LABELS


CORRUPTED = [
    ("", "not_json"),
    ("not json", "not_json"),
    (raw(8)[:200], "not_json"),
    ("MSH|^~\\&|LAB|ACME|||20261201||ORU^R01|1|P|2.5", "not_json"),
    ("[]", "not_fhir_bundle"),
    ('{"resourceType": "Patient", "id": "p1"}', "not_fhir_bundle"),
    (bad_date(), "not_fhir_bundle"),
    (json.dumps({"resourceType": "Bundle", "type": "collection", "entry": []}), "not_one_service_request"),
    (without("ServiceRequest"), "not_one_service_request"),
    (twice("ServiceRequest"), "not_one_service_request"),
    (without("Patient"), "not_one_patient"),
    (twice("Patient"), "not_one_patient"),
    (no_authored_on(), "no_authored_on"),
]


@pytest.mark.req("R-M8")
def test_outcome_check_returns_the_cli_output(tmp_path: Path) -> None:
    response = post(client(tmp_path), raw(8))
    printed: list[str] = []
    code = cli_main(
        ["check", str(SYNTHETIC / "bundle-08.json"), "--audit", str(tmp_path / "cli.jsonl")],
        factory=FakeFactory(),
        out=printed.append,
        env=ENV,
    )
    assert response.status_code == 200
    assert code == 0
    assert response.text == printed[-1]
    assert Output.model_validate_json(response.text).degraded is False


@pytest.mark.req("R-M8")
def test_plain_json_media_type_is_accepted(tmp_path: Path) -> None:
    response = post(client(tmp_path), raw(8), "application/json; charset=utf-8")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith(FHIR)


@pytest.mark.req("R-M8")
def test_response_has_timing_and_request_id_headers(tmp_path: Path) -> None:
    response = post(client(tmp_path), raw(8))
    assert re.fullmatch(r"check;dur=\d+", response.headers["server-timing"])
    assert re.fullmatch(r"[0-9a-f]{32}", response.headers["x-request-id"])
    line = json.loads((tmp_path / "audit.jsonl").read_text(encoding="utf-8").splitlines()[-1])
    assert line["request_id"] == response.headers["x-request-id"]


@pytest.mark.req("R-M9")
def test_model_down_gives_degraded_result(tmp_path: Path) -> None:
    response = post(client(tmp_path, FakeFactory(answer_down)), raw(8))
    output = response.json()
    assert response.status_code == 200
    assert output["degraded"] is True
    assert output["versions"]["model"] == "none"
    assert audit_lines(tmp_path)[-1]["route"] == "rules_only"


@pytest.mark.req("R-M1")
@pytest.mark.parametrize(("body", "reason"), CORRUPTED)
def test_corrupted_input_gives_bad_bundle_with_reason(tmp_path: Path, body: str, reason: str) -> None:
    response = post(client(tmp_path), body)
    assert response.status_code == 422
    assert response.json() == {"error_code": "bad_bundle", "reason": reason}
    assert audit_lines(tmp_path)[-1]["result"] == "bad_bundle"


@pytest.mark.req("R-M1")
def test_bytes_that_are_not_utf8_give_not_json(tmp_path: Path) -> None:
    response = post(client(tmp_path), b"\xff\xfe\x00{")
    assert response.json() == {"error_code": "bad_bundle", "reason": "not_json"}


@pytest.mark.req("R-M1")
@pytest.mark.parametrize("media", ["text/plain", "application/xml", "application/hl7-v2", ""])
def test_other_media_types_are_refused(tmp_path: Path, media: str) -> None:
    response = post(client(tmp_path), raw(8), media)
    assert response.status_code == 415
    assert response.json() == {"error_code": "unsupported_media_type"}


@pytest.mark.req("R-M1")
def test_body_over_the_limit_is_refused(tmp_path: Path) -> None:
    response = post(client(tmp_path), b" " * (MAX_BODY_BYTES + 1))
    assert response.status_code == 413
    assert response.json() == {"error_code": "body_too_large"}


@pytest.mark.req("R-M1")
def test_chunked_body_over_the_limit_is_refused(tmp_path: Path) -> None:
    chunks = (b" " * 65_536 for _ in range(MAX_BODY_BYTES // 65_536 + 2))
    response = client(tmp_path).post("/v1/check", content=chunks, headers={"content-type": FHIR})
    assert response.status_code == 413
    assert response.json() == {"error_code": "body_too_large"}


@pytest.mark.req("R-M10")
@pytest.mark.parametrize("body", [raw(8), without("Patient"), raw(8)[:200]])
def test_responses_and_audit_hold_no_referral_text(tmp_path: Path, body: str) -> None:
    api = client(tmp_path)
    refused = post(api, body)
    wrong_type = post(api, body, "text/plain")
    logged = (tmp_path / "audit.jsonl").read_text(encoding="utf-8")
    texts = [wrong_type.text, logged] + ([] if refused.status_code == 200 else [refused.text])
    assert not any(word in text for word in referral_words() for text in texts)


@pytest.mark.req("R-M10")
def test_each_request_writes_one_audit_line(tmp_path: Path) -> None:
    api = client(tmp_path)
    post(api, raw(8))
    post(api, "not json")
    post(api, raw(8), "text/plain")
    post(api, b" " * (MAX_BODY_BYTES + 1))
    lines = audit_lines(tmp_path)
    assert [line["result"] for line in lines] == ["ok", "bad_bundle", "unsupported_media_type", "body_too_large"]
    assert all(tuple(line) == AUDIT_FIELDS for line in lines)
    assert {line["user"] for line in lines} == {"api-user"}


@pytest.mark.req("R-M10")
def test_unexpected_error_gives_a_code_and_one_audit_line(tmp_path: Path) -> None:
    response = post(client(tmp_path, BrokenFactory()), raw(8))
    assert response.status_code == 500
    assert response.json() == {"error_code": "error"}
    assert [line["result"] for line in audit_lines(tmp_path)] == ["error"]


@pytest.mark.req("R-M10")
def test_unexpected_error_does_not_reach_the_server_log(tmp_path: Path) -> None:
    app = create_app(BrokenFactory(), env=ENV, models=MODELS, audit=tmp_path / "audit.jsonl")
    response = post(TestClient(app, raise_server_exceptions=True, headers=CREDENTIAL), raw(8))
    assert response.json() == {"error_code": "error"}


@pytest.mark.req("R-M10")
def test_an_error_outside_the_check_writes_its_type_and_one_audit_line(tmp_path: Path) -> None:
    stream = io.StringIO()
    setup_logging("info", stream)
    app = create_app(FakeFactory(), env=ENV, models=MODELS, audit=tmp_path / "audit.jsonl")

    def broken() -> None:
        raise KeyError("Synthetic referral text")

    app.add_api_route("/broken", broken)
    response = TestClient(app, raise_server_exceptions=False, headers=CREDENTIAL).get("/broken")
    assert (response.status_code, response.json()) == (500, {"error_code": "error"})
    assert [line["result"] for line in audit_lines(tmp_path)] == ["error"]
    found = [json.loads(line) for line in stream.getvalue().splitlines()]
    assert [line.get("error_type") for line in found if line["event"] == "check_error"] == ["KeyError"]
    assert "Synthetic" not in stream.getvalue()


@pytest.mark.req("R-M10")
def test_wrong_method_gives_a_code_only(tmp_path: Path) -> None:
    response = client(tmp_path).get("/v1/check")
    assert response.status_code == 405
    assert response.json() == {"error_code": "method_not_allowed"}


@pytest.mark.req("R-M10")
def test_api_does_not_start_without_the_audit_key(tmp_path: Path) -> None:
    with pytest.raises(AuditKeyMissing):
        create_app(FakeFactory(), env={}, models=MODELS, audit=tmp_path / "audit.jsonl")


@pytest.mark.req("R-M10")
def test_api_does_not_start_with_a_short_audit_key(tmp_path: Path) -> None:
    with pytest.raises(AuditKeyMissing):
        create_app(FakeFactory(), env={**ENV, "AUDIT_HMAC_KEY": "x"}, models=MODELS, audit=tmp_path / "audit.jsonl")


@pytest.mark.req("R-M10")
def test_api_does_not_start_with_a_short_password(tmp_path: Path) -> None:
    env = {**ENV, "REFGAP_API_PASSWORD": "short-password"}
    with pytest.raises(ApiAuthMissing):
        create_app(FakeFactory(), env=env, models=MODELS, audit=tmp_path / "audit.jsonl")


@pytest.mark.req("R-M4")
def test_api_does_not_start_on_a_remote_model_route(tmp_path: Path) -> None:
    env = {**ENV, "REFGAP_PROVIDER": "ai_gateway", "AI_GATEWAY_API_KEY": "test-gateway-key"}
    with pytest.raises(RemoteRouteRefused):
        create_app(FakeFactory(), env=env, models=PRODUCTION, audit=tmp_path / "audit.jsonl")


@pytest.mark.req("R-M4")
def test_api_does_not_start_on_a_selected_openrouter_model(tmp_path: Path) -> None:
    env = {
        **ENV,
        "REFGAP_PROVIDER": "openrouter",
        "REFGAP_MODEL": "openrouter/gemini-3.8-flash",
        "ROUTER_API_KEY": "test-router-key",
    }
    with pytest.raises(RemoteRouteRefused):
        create_app(FakeFactory(), env=env, models=MODELS, audit=tmp_path / "audit.jsonl")


@pytest.mark.req("R-M9")
def test_api_does_not_start_on_openrouter_without_a_model(tmp_path: Path) -> None:
    env = {**ENV, "REFGAP_PROVIDER": "openrouter", "ROUTER_API_KEY": "test-router-key"}
    with pytest.raises(ConfigError) as error:
        create_app(FakeFactory(), env=env, models=MODELS, audit=tmp_path / "audit.jsonl")
    assert error.value.code == "model_missing"


@pytest.mark.req("R-M8")
def test_health_calls_no_model(tmp_path: Path) -> None:
    response = client(tmp_path, BrokenFactory()).get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert audit_lines(tmp_path) == []


@pytest.mark.req("R-M4")
def test_a_models_edit_after_start_does_not_reach_a_remote_host(tmp_path: Path) -> None:
    models = tmp_path / "models.yaml"
    models.write_bytes(MODELS.read_bytes())
    log = HostLog([])
    app = create_app(log, env=ENV, models=models, audit=tmp_path / "audit.jsonl")
    with_remote_default(MODELS, models)
    response = post(TestClient(app, raise_server_exceptions=False, headers=CREDENTIAL), raw(8))
    assert response.status_code == 200
    assert log.hosts
    assert set(log.hosts) <= {"localhost", "127.0.0.1", "::1"}


@pytest.mark.req("R-M8")
def test_swagger_lists_the_check_with_examples(tmp_path: Path) -> None:
    app = create_app(
        FakeFactory(),
        env={**ENV, "REFGAP_API_DOCS": "on"},
        models=MODELS,
        audit=tmp_path / "audit.jsonl",
        clock=FixedClock(),
    )
    api = TestClient(app, raise_server_exceptions=False, headers=CREDENTIAL)
    schema = api.get("/openapi.json").json()
    content = schema["paths"]["/v1/check"]["post"]["requestBody"]["content"]
    assert {"bundle-08", "bundle-06", "bundle-19", "no-patient", "two-service-requests"} <= set(
        content[FHIR]["examples"]
    )
    assert set(content["text/plain"]["examples"]) == {"hl7-v2"}
    assert api.get("/docs").status_code == 200


@pytest.mark.req("R-M10")
def test_server_does_not_start_without_the_audit_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("AUDIT_HMAC_KEY", raising=False)
    with pytest.raises(SystemExit) as stopped:
        api.main.main()
    assert stopped.value.code == 3


@pytest.mark.req("R-M4")
def test_server_binds_to_the_loopback_host_only(monkeypatch: pytest.MonkeyPatch) -> None:
    seen: dict[str, Any] = {}
    monkeypatch.setattr(api.main, "build", lambda settings: "app")
    monkeypatch.setattr(uvicorn, "run", lambda app, **kwargs: seen.update(kwargs))
    api.main.main()
    assert seen["host"] == "127.0.0.1"
    assert seen["port"] == 8000


@pytest.mark.req("R-M10")
def test_unwritable_audit_gives_503_and_no_result(tmp_path: Path) -> None:
    blocked = tmp_path / "file"
    blocked.write_text("x", encoding="utf-8")
    app = create_app(FakeFactory(), env=ENV, models=MODELS, audit=blocked / "audit.jsonl")
    response = post(TestClient(app, raise_server_exceptions=False, headers=CREDENTIAL), raw(8))
    assert response.status_code == 503
    assert response.json() == {"error_code": "audit_unavailable"}


@dataclass
class Gated:
    entered: threading.Event
    gate: threading.Event

    def __call__(self, name: str, entry: ModelEntry, route: Route) -> ModelClient:
        def reply(prompt: str) -> str:
            if prompt == WARM_UP_TEXT:
                return answer_missing(prompt)
            self.entered.set()
            self.gate.wait()
            return answer_missing(prompt)

        return Fake(route.host, reply)


@pytest.mark.req("R-M9")
def test_over_the_thread_cap_of_models_yaml_a_check_is_degraded_at_once(tmp_path: Path) -> None:
    models = tmp_path / "models.yaml"
    text = MODELS.read_text(encoding="utf-8")
    models.write_text(re.sub(r"limit: \{ threads: \d+ \}", "limit: { threads: 1 }", text), encoding="utf-8")
    factory = Gated(threading.Event(), threading.Event())
    app = create_app(factory, env=ENV, models=models, audit=tmp_path / "audit.jsonl", clock=FixedClock())
    api = TestClient(app, raise_server_exceptions=False, headers=CREDENTIAL)
    first: list[Any] = []
    slow = threading.Thread(target=lambda: first.append(post(api, raw(8))))
    slow.start()
    factory.entered.wait()
    second = post(api, raw(8))
    factory.gate.set()
    slow.join()
    assert (second.status_code, second.json()["degraded"]) == (200, True)
    assert [line["result"] for line in audit_lines(tmp_path)] == ["model_busy", "ok"]
