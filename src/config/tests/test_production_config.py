from pathlib import Path

import pytest

from config import load_models

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
PRODUCTION = ROOT / "models.production.yaml"
GATEWAY_HOST = "ai-gateway.acme.example"


@pytest.mark.req("R-M4")
def test_production_config_allows_only_the_gateway_host() -> None:
    config = load_models(PRODUCTION)
    assert config.allowed_hosts() == {GATEWAY_HOST}


@pytest.mark.req("R-M4")
def test_production_config_has_no_openrouter_entry() -> None:
    config = load_models(PRODUCTION)
    assert all(route.kind != "openrouter" for route in config.routes.values())
    assert all(not name.startswith("openrouter/") for name in config.models)
    assert "openrouter" not in PRODUCTION.read_text(encoding="utf-8")


@pytest.mark.req("R-M4")
def test_production_config_has_the_extract_role_only_with_a_key_from_the_environment() -> None:
    config = load_models(PRODUCTION)
    assert list(config.roles) == ["extract"]
    assert config.host_of(config.role_models("extract")[0]) == GATEWAY_HOST
    assert all(route.key_env for route in config.routes.values())
