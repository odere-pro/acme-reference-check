import re
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from api import MAX_BODY_BYTES, create_app
from api.tests.test_api import CREDENTIAL, ENV, FHIR, MODELS, ROOT, BrokenFactory, FakeFactory, answer_down, raw
from api.tests.test_oidc import send
from kernel.fakes import FixedClock
from pipeline import Output
from secure.tests.test_token import bearer, token

pytestmark = pytest.mark.req("R-M8")

CHECK = "/v1/check"
FEEDBACK = "/v1/feedback"
GOOD_FEEDBACK = {"request_id": "r-1", "element": "ecg", "action": "dismiss"}
USAGE = ROOT / "docs" / "usage.md"
Send = Callable[[Path], tuple[str, str, Any]]


def client(tmp_path: Path, factory: Any = None, audit: Path | None = None, feedback: Path | None = None) -> TestClient:
    app = create_app(
        factory or FakeFactory(),
        env={**ENV, "REFGAP_API_DOCS": "on"},
        models=MODELS,
        audit=audit or tmp_path / "audit.jsonl",
        feedback=feedback or tmp_path / "feedback.jsonl",
        clock=FixedClock(),
    )
    return TestClient(app, raise_server_exceptions=False, headers=CREDENTIAL)


def schema(tmp_path: Path) -> dict[str, Any]:
    loaded: dict[str, Any] = client(tmp_path).get("/openapi.json").json()
    return loaded


def check(tmp_path: Path, body: str = "", media: str = FHIR, factory: Any = None, audit: Path | None = None) -> Any:
    return client(tmp_path, factory, audit).post(CHECK, content=body or raw(8), headers={"content-type": media})


def blocked(tmp_path: Path) -> Path:
    (tmp_path / "file").write_text("x")
    return tmp_path / "file" / "log.jsonl"


CALLS: dict[str, Send] = {
    "health": lambda p: ("get", "/health", client(p).get("/health")),
    "ready": lambda p: ("get", "/ready", client(p).get("/ready")),
    "not ready": lambda p: ("get", "/ready", client(p, FakeFactory(answer_down)).get("/ready")),
    "result": lambda p: ("post", CHECK, check(p)),
    "no credential": lambda p: ("post", CHECK, client(p).post(CHECK, headers={"authorization": ""})),
    "no care": lambda p: ("post", CHECK, send(p, bearer(token(clinician_id="clinician-0002")))),
    "too large": lambda p: ("post", CHECK, check(p, "x" * (MAX_BODY_BYTES + 1))),
    "media type": lambda p: ("post", CHECK, check(p, "MSH|", "text/plain")),
    "bad bundle": lambda p: ("post", CHECK, check(p, "[]")),
    "internal": lambda p: ("post", CHECK, check(p, factory=BrokenFactory())),
    "no audit": lambda p: ("post", CHECK, check(p, audit=blocked(p))),
    "feedback": lambda p: ("post", FEEDBACK, client(p).post(FEEDBACK, json=GOOD_FEEDBACK)),
    "bad feedback": lambda p: ("post", FEEDBACK, client(p).post(FEEDBACK, json={})),
    "no feedback log": lambda p: ("post", FEEDBACK, client(p, feedback=blocked(p)).post(FEEDBACK, json=GOOD_FEEDBACK)),
}


@pytest.mark.parametrize("name", CALLS)
def test_outcome_the_schema_declares_the_status_the_media_type_and_the_code_of_each_answer(
    tmp_path: Path, name: str
) -> None:
    method, path, response = CALLS[name](tmp_path)
    declared = schema(tmp_path)["paths"][path][method]["responses"][str(response.status_code)]
    assert list(declared["content"]) == [response.headers["content-type"]]
    if response.status_code != 200:
        assert f"`{response.json()['error_code']}`" in declared["description"]


def test_each_error_has_the_schema_of_the_codes_only_body(tmp_path: Path) -> None:
    found = schema(tmp_path)
    assert set(found["components"]["schemas"]["ErrorBody"]["properties"]) == {"error_code", "reason"}
    assert "HTTPValidationError" not in found["components"]["schemas"]
    for methods in found["paths"].values():
        for operation in methods.values():
            for status, answer in operation["responses"].items():
                if status != "200":
                    body = answer["content"]["application/json"]["schema"]
                    assert body == {"$ref": "#/components/schemas/ErrorBody"}


def test_a_result_has_the_schema_of_the_output_contract(tmp_path: Path) -> None:
    found = schema(tmp_path)
    result = found["paths"][CHECK]["post"]["responses"]["200"]["content"][FHIR]["schema"]
    assert result == {"$ref": "#/components/schemas/Output"}
    assert set(found["components"]["schemas"]["Output"]["properties"]) == set(Output.model_fields)


def test_each_route_has_a_summary_and_the_refused_media_type_has_a_mark(tmp_path: Path) -> None:
    paths = schema(tmp_path)["paths"]
    summaries = [operation["summary"] for methods in paths.values() for operation in methods.values()]
    assert len(set(summaries)) == 4
    assert all(len(text.split()) > 3 for text in summaries)
    content = paths[CHECK]["post"]["requestBody"]["content"]
    assert [media for media, body in content.items() if body.get("x-refused")] == ["text/plain"]


def test_the_usage_guide_lists_each_declared_status(tmp_path: Path) -> None:
    part = USAGE.read_text(encoding="utf-8").split("### HTTP status codes")[1].split("\n## ")[0]
    paths = schema(tmp_path)["paths"].values()
    declared = {status for methods in paths for operation in methods.values() for status in operation["responses"]}
    assert set(re.findall(r"^\| (\d{3}) \|", part, re.M)) == declared
