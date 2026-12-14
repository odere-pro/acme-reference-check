import pytest

from config import MODEL_MISSING, ConfigError, RunConfig, Settings, load_models, resolve, validate_run

LOCAL = "local/gemma4:e4b-mlx"
SOL = "openrouter/gpt-6.2-sol"
NEON = "openrouter/gemini-4-neon"
FLASH = "openrouter/gemini-3.8-flash"
KEYS = {"ROUTER_API_KEY": "test-router-key"}

ROWS = [
    ((None, None), (None, None), ("local", LOCAL)),
    ((None, None), ("openrouter", SOL), ("openrouter", SOL)),
    (("openrouter", NEON), ("openrouter", SOL), ("openrouter", NEON)),
    ((None, FLASH), ("openrouter", SOL), ("openrouter", FLASH)),
    (("local", None), ("openrouter", None), ("local", LOCAL)),
    ((" ", ""), (None, None), ("local", LOCAL)),
]


@pytest.mark.req("R-M10")
@pytest.mark.parametrize(("options", "variables", "expected"), ROWS)
def test_an_option_wins_over_its_variable_and_the_route_default_comes_last(
    options: tuple[str | None, str | None], variables: tuple[str | None, str | None], expected: tuple[str, str]
) -> None:
    settings = Settings(provider=variables[0], model=variables[1])
    run = resolve(load_models(), settings, *options)
    assert (run.route, run.model) == expected


@pytest.mark.req("R-M10")
def test_a_route_without_a_default_model_needs_a_model() -> None:
    with pytest.raises(ConfigError) as error:
        resolve(load_models(), Settings(provider="openrouter"))
    assert error.value.code == MODEL_MISSING


@pytest.mark.req("R-M10")
def test_validate_run_stops_a_route_without_its_key() -> None:
    config = load_models()
    validate_run(config, RunConfig("local", LOCAL), {}, "extract@v1")
    with pytest.raises(ConfigError) as error:
        validate_run(config, RunConfig("openrouter", SOL), {}, "extract@v1")
    assert error.value.code == "key_missing"
