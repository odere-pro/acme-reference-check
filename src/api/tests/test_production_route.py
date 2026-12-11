from pathlib import Path
from typing import Any

import pytest
import yaml
from fastapi.testclient import TestClient

from api import RemoteRouteRefused, create_app
from api.tests.test_api import CREDENTIAL, ENV, PRODUCTION, HostLog, post, raw
from config import ConfigError, ModelEntry, Route

pytestmark = pytest.mark.req("R-M4")

GATEWAY_ENV = {**ENV, "REFGAP_PROVIDER": "ai_gateway", "AI_GATEWAY_API_KEY": "test-gateway-key"}
DIGEST = "gateway-build-1"
MODEL = "ai_gateway/gemma4:e4b"


def served(entry: ModelEntry, route: Route) -> str | None:
    return DIGEST


def _production(tmp_path: Path, result: str = "pass", host: str = "ai-gateway.acme.example") -> Path:
    data: dict[str, Any] = yaml.safe_load(PRODUCTION.read_text(encoding="utf-8"))
    entry = data["models"][MODEL]
    entry["eval"] = {"model": entry["id"], "result": result, "prompt": "extract@v2", "source": "test", "digest": DIGEST}
    route = data["routes"]["ai_gateway"]
    route["base_url"] = route["base_url"].replace("ai-gateway.acme.example", host)
    path = tmp_path / "models.production.yaml"
    path.write_text(yaml.safe_dump(data), encoding="utf-8")
    return path


def test_the_api_runs_a_check_on_the_production_route_with_a_passing_eval(tmp_path: Path) -> None:
    log = HostLog([])
    app = create_app(log, env=GATEWAY_ENV, models=_production(tmp_path), audit=tmp_path / "a.jsonl", digests=served)
    response = post(TestClient(app, raise_server_exceptions=False, headers=CREDENTIAL), raw(8))
    assert response.status_code == 200
    assert response.json()["versions"]["model"] == MODEL
    assert set(log.hosts) == {"ai-gateway.acme.example"}


def test_a_production_route_with_a_host_off_the_allowlist_is_refused(tmp_path: Path) -> None:
    models = _production(tmp_path, host="evil.example")
    with pytest.raises(RemoteRouteRefused):
        create_app(HostLog([]), env=GATEWAY_ENV, models=models, audit=tmp_path / "a.jsonl", digests=served)


def test_a_production_route_with_a_failed_eval_is_refused(tmp_path: Path) -> None:
    models = _production(tmp_path, result="fail")
    with pytest.raises(RemoteRouteRefused):
        create_app(HostLog([]), env=GATEWAY_ENV, models=models, audit=tmp_path / "a.jsonl", digests=served)


def test_a_new_build_on_the_production_route_stops_the_start(tmp_path: Path) -> None:
    with pytest.raises(ConfigError) as error:
        create_app(
            HostLog([]),
            env=GATEWAY_ENV,
            models=_production(tmp_path),
            audit=tmp_path / "a.jsonl",
            digests=lambda entry, route: "gateway-build-2",
        )
    assert error.value.code == "model_not_evaluated"
