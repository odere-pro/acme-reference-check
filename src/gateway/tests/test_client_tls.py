import shutil
import ssl
import subprocess
from pathlib import Path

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


def test_a_route_without_a_pair_gives_no_client_context() -> None:
    _, route = _gateway(None, None)
    assert client_tls(route) is None


def test_a_synthetic_pair_loads_into_the_client_context(pair: tuple[str, str]) -> None:
    _, route = _gateway(*pair)
    context = client_tls(route)
    assert isinstance(context, ssl.SSLContext)
    assert context.verify_mode == ssl.CERT_REQUIRED


def test_the_http_client_of_the_gateway_route_holds_the_client_context(
    pair: tuple[str, str], monkeypatch: pytest.MonkeyPatch
) -> None:
    entry, route = _gateway(*pair)
    context = client_tls(route)
    monkeypatch.setattr(clients, "client_tls", lambda _route: context)
    http = clients._http(route, None)
    assert http is not None
    assert http._transport._pool._ssl_context is context  # type: ignore[attr-defined]
    assert AgentClient(entry, route, KEYS).host == "ai-gateway.acme.example"


@pytest.mark.parametrize("missing", ["cert", "key"])
def test_a_missing_file_of_the_pair_gives_bad_config(pair: tuple[str, str], tmp_path: Path, missing: str) -> None:
    cert, key = pair
    gone = str(tmp_path / "gone.pem")
    _, route = _gateway(gone if missing == "cert" else cert, gone if missing == "key" else key)
    with pytest.raises(RuntimeError, match=Code.BAD_CONFIG.value):
        client_tls(route)


def test_a_key_of_another_pair_gives_bad_config(pair: tuple[str, str], tmp_path: Path) -> None:
    cert, _ = pair
    other = tmp_path / "other.key"
    other.write_text("not a key\n", encoding="utf-8")
    _, route = _gateway(cert, str(other))
    with pytest.raises(RuntimeError, match=Code.BAD_CONFIG.value):
        client_tls(route)
