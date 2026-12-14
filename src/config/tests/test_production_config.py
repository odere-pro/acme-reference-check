from pathlib import Path

import pytest
import yaml

from config import ConfigError, RunConfig, load_models, select_model, validate_run

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
PRODUCTION = ROOT / "models.production.yaml"
GATEWAY_HOST = "ai-gateway.acme.example"
GATEWAY_KEYS = {"AI_GATEWAY_API_KEY": "test-gateway-key"}
PROMPT = "extract@v1"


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


@pytest.mark.req("R-M11")
def test_production_model_without_an_eval_record_stops_the_start() -> None:
    config = load_models(PRODUCTION)
    model = select_model(config, "ai_gateway", None, GATEWAY_KEYS)
    assert config.models[model].eval is None
    with pytest.raises(ConfigError) as error:
        validate_run(config, RunConfig("ai_gateway", model), GATEWAY_KEYS, PROMPT)
    assert error.value.code == "model_not_evaluated"


@pytest.mark.req("R-M11")
def test_production_model_with_a_passing_eval_of_its_id_starts(tmp_path: Path) -> None:
    raw = yaml.safe_load(PRODUCTION.read_text(encoding="utf-8"))
    entry = raw["models"]["ai_gateway/gemma4:e4b"]
    entry["eval"] = {"model": entry["id"], "result": "pass", "prompt": PROMPT, "source": "test", "digest": "build-1"}
    path = tmp_path / "models.yaml"
    path.write_text(yaml.safe_dump(raw), encoding="utf-8")
    config = load_models(path)
    run = RunConfig("ai_gateway", "ai_gateway/gemma4:e4b")
    validate_run(config, run, GATEWAY_KEYS, PROMPT, lambda entry, route: "build-1")
    assert config.models[run.model].eval is not None
