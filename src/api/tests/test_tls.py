from pathlib import Path
from typing import Any

import pytest
import uvicorn

import api.main
from api.tests.test_api import ENV

pytestmark = pytest.mark.req("R-M10")

LIMITS = {"timeout_keep_alive": 5, "limit_concurrency": 16, "backlog": 64}
PLAIN = {"host": "127.0.0.1", "port": 8000, "ssl_certfile": None, "ssl_keyfile": None, **LIMITS}


def start(monkeypatch: pytest.MonkeyPatch, tls: dict[str, str]) -> list[dict[str, Any]]:
    for name, value in {**ENV, **tls}.items():
        monkeypatch.setenv(name, value)
    for name in {"REFGAP_TLS_CERT", "REFGAP_TLS_KEY"} - set(tls):
        monkeypatch.delenv(name, raising=False)
    calls: list[dict[str, Any]] = []
    monkeypatch.setattr(api.main, "build", lambda settings: object())
    monkeypatch.setattr(uvicorn, "run", lambda app, **kwargs: calls.append(kwargs))
    api.main.main()
    return calls


def synthetic_pair(tmp_path: Path) -> dict[str, str]:
    cert, key = tmp_path / "cert.pem", tmp_path / "key.pem"
    cert.write_text("synthetic certificate", encoding="utf-8")
    key.write_text("synthetic key", encoding="utf-8")
    return {"REFGAP_TLS_CERT": str(cert), "REFGAP_TLS_KEY": str(key)}


@pytest.mark.parametrize("name", ["REFGAP_TLS_CERT", "REFGAP_TLS_KEY"])
def test_outcome_one_tls_value_alone_stops_the_start_with_exit_2(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], name: str
) -> None:
    one = {name: synthetic_pair(tmp_path)[name]}
    with pytest.raises(SystemExit) as stopped:
        start(monkeypatch, one)
    assert stopped.value.code == 2
    assert capsys.readouterr().err.startswith("bad_tls_config: ")


def test_outcome_both_tls_values_go_to_the_server(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    pair = synthetic_pair(tmp_path)
    calls = start(monkeypatch, pair)
    assert calls == [
        {
            "host": "127.0.0.1",
            "port": 8000,
            "ssl_certfile": pair["REFGAP_TLS_CERT"],
            "ssl_keyfile": pair["REFGAP_TLS_KEY"],
            **LIMITS,
        }
    ]


def test_outcome_no_tls_values_start_plain_http(monkeypatch: pytest.MonkeyPatch) -> None:
    assert start(monkeypatch, {}) == [PLAIN]


def test_outcome_empty_tls_values_start_plain_http(monkeypatch: pytest.MonkeyPatch) -> None:
    assert start(monkeypatch, {"REFGAP_TLS_CERT": " ", "REFGAP_TLS_KEY": ""}) == [PLAIN]


@pytest.mark.parametrize("name", ["REFGAP_TLS_CERT", "REFGAP_TLS_KEY"])
def test_outcome_a_missing_tls_file_stops_the_start_with_a_code_and_no_traceback(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], name: str
) -> None:
    pair = {**synthetic_pair(tmp_path), name: str(tmp_path / "missing.pem")}
    with pytest.raises(SystemExit) as stopped:
        start(monkeypatch, pair)
    assert stopped.value.code == 2
    err = capsys.readouterr().err
    assert err.startswith("bad_tls_config: ")
    assert "Traceback" not in err
    assert "missing.pem" not in err
