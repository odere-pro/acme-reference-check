from pathlib import Path

import pytest

from config import Attempt, RunConfig, Settings, attempts, load_models, resolve

ROOT = Path(__file__).resolve().parents[3]
LOCAL = "local/gemma4:e4b-mlx"
SOL = "openrouter/gpt-6.2-sol"
LIMIT_S = 10.0


@pytest.mark.req("R-M9")
@pytest.mark.parametrize(
    ("route", "model", "expected"),
    [
        (None, None, (Attempt(LOCAL, LIMIT_S),)),
        ("openrouter", SOL, (Attempt(SOL, 6.0), Attempt(LOCAL, LIMIT_S))),
    ],
)
def test_the_chain_gives_each_run_its_models_in_order_with_their_time(
    route: str | None, model: str | None, expected: tuple[Attempt, ...]
) -> None:
    config = load_models()
    run = resolve(config, Settings(provider=route, model=model))
    assert attempts(config, run, LIMIT_S) == expected


@pytest.mark.req("R-M9")
def test_a_file_without_a_local_route_gives_one_attempt() -> None:
    config = load_models(ROOT / "models.production.yaml")
    run = RunConfig("ai_gateway", resolve(config, Settings(provider="ai_gateway")).model)
    assert attempts(config, run, LIMIT_S) == (Attempt(run.model, LIMIT_S),)
