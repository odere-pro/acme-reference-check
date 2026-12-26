import shutil
import ssl
import subprocess
import threading
from pathlib import Path
from typing import Any

import httpx
import httpx2
import pytest

from config import ModelEntry, Route, load_models
from gateway import clients
from gateway.clients import AgentClient, client_tls
from kernel import Code

pytestmark = [
    pytest.mark.req("R-M4"),
    pytest.mark.skipif(shutil.which("openssl") is None, reason="openssl"),
]

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
KEYS = {"AI_GATEWAY_API_KEY": "test-gateway-key"}
NEW_PAIR = ("openssl", "req", "-x509", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:prime256v1", "-nodes")
REPLY = {
    "id": "gen-1",
    "object": "chat.completion",
    "created": 0,
    "model": "gemma4:e4b",
    "choices": [{"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": "ok"}}],
    "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2},
}


@pytest.fixture
def pair(tmp_path: Path) -> tuple[str, str]:
    cert, key = tmp_path / "client.pem", tmp_path / "client.key"
    files = ["-keyout", str(key), "-out", str(cert), "-days", "1", "-subj", "/CN=synthetic-client.test"]
    subprocess.run([*NEW_PAIR, *files], check=True, capture_output=True)
    return str(cert), str(key)


def _gateway(cert: str | None, key: str | None) -> tuple[ModelEntry, Route]:
    config = load_models(ROOT / "models.production.yaml")
    route = config.routes["ai_gateway"].model_copy(update={"client_cert": cert, "client_key": key})
    return config.models["ai_gateway/gemma4:e4b"], route


def test_a_synthetic_pair_loads_into_a_client_context(pair: tuple[str, str]) -> None:
    client_tls.cache_clear()
    context = client_tls(*pair)
    assert isinstance(context, ssl.SSLContext)
    assert context.verify_mode == ssl.CERT_REQUIRED


def test_each_call_gets_its_own_client_and_the_context_loads_once(
    pair: tuple[str, str], monkeypatch: pytest.MonkeyPatch
) -> None:
    contexts: list[Any] = []

    def answer(request: httpx2.Request) -> httpx2.Response:
        return httpx2.Response(200, json=REPLY)

    def transport(**options: Any) -> httpx2.MockTransport:
        contexts.append(options["verify"])
        return httpx2.MockTransport(answer)

    monkeypatch.setattr(httpx2, "AsyncHTTPTransport", transport)
    client_tls.cache_clear()
    entry, route = _gateway(*pair)
    results: list[str] = []

    def call() -> None:
        results.append(AgentClient(entry, route, KEYS).complete("masked text", 5).text)

    for _ in range(2):
        thread = threading.Thread(target=call)
        thread.start()
        thread.join()
    client_tls.cache_clear()
    assert results == ["ok", "ok"]
    assert len(contexts) == 2 and contexts[0] is contexts[1]
    assert isinstance(contexts[0], ssl.SSLContext)


def test_the_agent_client_of_a_route_with_a_pair_calls_through_the_pair_client(
    pair: tuple[str, str], monkeypatch: pytest.MonkeyPatch
) -> None:
    sent: list[tuple[str, str]] = []

    def answer(request: httpx2.Request) -> httpx2.Response:
        return httpx2.Response(200, json=REPLY)

    def made(cert: str, key: str) -> httpx2.AsyncClient:
        sent.append((cert, key))
        return httpx2.AsyncClient(transport=httpx2.MockTransport(answer))  # lint-tests: ok a mock transport

    monkeypatch.setattr(clients, "tls_client", made)
    entry, route = _gateway(*pair)
    assert AgentClient(entry, route, KEYS).complete("masked text", 5).text == "ok"
    assert sent == [pair]


def _refuse(request: httpx.Request) -> httpx.Response:
    return httpx.Response(500)


def _given() -> httpx.AsyncClient:
    return httpx.AsyncClient(transport=httpx.MockTransport(_refuse))


def test_a_route_with_a_pair_refuses_a_given_http_client(pair: tuple[str, str]) -> None:
    entry, route = _gateway(*pair)
    given = _given()
    with pytest.raises(RuntimeError, match=Code.BAD_CONFIG.value):
        AgentClient(entry, route, KEYS, http_client=given)


@pytest.mark.parametrize("missing", ["cert", "key"])
def test_a_missing_file_of_the_pair_gives_bad_config(pair: tuple[str, str], tmp_path: Path, missing: str) -> None:
    cert, key = pair
    gone = str(tmp_path / "gone.pem")
    with pytest.raises(RuntimeError, match=Code.BAD_CONFIG.value):
        client_tls(gone if missing == "cert" else cert, gone if missing == "key" else key)


def test_a_key_that_is_not_a_key_gives_bad_config(pair: tuple[str, str], tmp_path: Path) -> None:
    other = tmp_path / "other.key"
    other.write_text("not a key\n", encoding="utf-8")
    with pytest.raises(RuntimeError, match=Code.BAD_CONFIG.value):
        client_tls(pair[0], str(other))
