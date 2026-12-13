from pathlib import Path

import pytest

from config import ConfigError, load_models, select_model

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
def test_production_provider_gives_the_gateway_model_only_with_its_key() -> None:
    config = load_models(PRODUCTION)
    model = select_model(config, "ai_gateway", None, {"AI_GATEWAY_API_KEY": "test-gateway-key"})
    assert config.host_of(model) == GATEWAY_HOST
    with pytest.raises(ConfigError) as error:
        select_model(config, "ai_gateway", None, {})
    assert error.value.code == "key_missing"
