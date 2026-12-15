import hashlib
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api import create_app
from api.docs import SWAGGER_DIR, docs_on
from api.tests.test_api import CREDENTIAL, ENV, MODELS, FakeFactory
from kernel.fakes import FixedClock

pytestmark = pytest.mark.req("R-M10")

PINNED = {
    "swagger-ui-bundle.js": "b164c5a22535e40dae08c00271674a67e437ec195098c55fcedf8ffac7ac3c88",
    "swagger-ui.css": "7eb9f5a125e4bc9b3f0b71869b66d1a3d7c501f972f53d44ef91c2ae6c5bda5e",
    "favicon-32x32.png": "3ed612f41e050ca5e7000cad6f1cbe7e7da39f65fca99c02e99e6591056e5837",
}
HEADERS = {
    "x-content-type-options": "nosniff",
    "x-frame-options": "DENY",
    "referrer-policy": "no-referrer",
    "cache-control": "no-store",
}


def api(tmp_path: Path, docs: str | None = None) -> TestClient:
    env = ENV if docs is None else {**ENV, "REFGAP_API_DOCS": docs}
    app = create_app(FakeFactory(), env=env, models=MODELS, audit=tmp_path / "audit.jsonl", clock=FixedClock())
    return TestClient(app, raise_server_exceptions=False, headers=CREDENTIAL)


@pytest.mark.parametrize("docs", [None, "", "off", "yes"])
def test_outcome_swagger_is_off_unless_the_setting_turns_it_on(tmp_path: Path, docs: str | None) -> None:
    client = api(tmp_path, docs)
    for path in ("/docs", "/openapi.json", "/redoc", "/docs/static/swagger-ui-bundle.js"):
        assert client.get(path).status_code == 404


@pytest.mark.parametrize("docs", ["on", " ON "])
def test_the_setting_turns_swagger_on(docs: str) -> None:
    assert docs_on({"REFGAP_API_DOCS": docs})


def test_outcome_swagger_loads_only_local_files(tmp_path: Path) -> None:
    client = api(tmp_path, "on")
    page = client.get("/docs")
    assert page.status_code == 200
    assert "http" not in page.text
    assert "<script>" not in page.text
    for name in (*PINNED, "init.js"):
        assert client.get(f"/docs/static/{name}").status_code == 200
    assert client.get("/openapi.json").status_code == 200
    assert client.get("/redoc").status_code == 404


def test_the_vendored_swagger_files_have_the_pinned_hashes() -> None:
    for name, digest in PINNED.items():
        assert hashlib.sha256((SWAGGER_DIR / name).read_bytes()).hexdigest() == digest


@pytest.mark.parametrize("path", ["/health", "/v1/check", "/docs"])
def test_outcome_each_response_has_the_security_headers(tmp_path: Path, path: str) -> None:
    response = api(tmp_path, "on").get(path)
    assert {name: response.headers[name] for name in HEADERS} == HEADERS
    assert "frame-ancestors 'none'" in response.headers["content-security-policy"]
    assert "access-control-allow-origin" not in response.headers


def test_a_refused_request_has_the_security_headers(tmp_path: Path) -> None:
    app = create_app(FakeFactory(), env=ENV, models=MODELS, audit=tmp_path / "audit.jsonl", clock=FixedClock())
    response = TestClient(app).get("/v1/check")
    assert response.status_code == 401
    assert response.headers["cache-control"] == "no-store"
    assert response.headers["content-security-policy"] == "default-src 'none'; frame-ancestors 'none'"


def test_a_cors_preflight_gets_no_allow_origin(tmp_path: Path) -> None:
    headers = {"origin": "null", "access-control-request-method": "POST"}
    response = api(tmp_path).options("/v1/check", headers=headers)
    assert "access-control-allow-origin" not in response.headers
