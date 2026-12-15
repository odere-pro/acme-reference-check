from pathlib import Path
from typing import Any

import pytest
import yaml

from config import ConfigError, ModelEntry, Route, RunConfig, load_models
from config.files import load_prompt, load_rules
from extract import PROMPT_VERSION
from pipeline import Deps, preflight
from pipeline.tests.test_retry import FlakyFactory

pytestmark = pytest.mark.req("R-M11")

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
KEYS = {"ROUTER_API_KEY": "test-router-key"}
DIGEST = "openai/gpt-6.2-sol-20261201"


def _deps(tmp_path: Path, served: str | None, factory: FlakyFactory | None = None) -> Deps:
    data: dict[str, Any] = yaml.safe_load((ROOT / "models.yaml").read_text(encoding="utf-8"))
    name = "openrouter/gpt-6.2-sol"
    data["models"][name]["eval"]["digest"] = DIGEST
    data["models"][name]["eval"]["prompt"] = PROMPT_VERSION
    path = tmp_path / "models.yaml"
    path.write_text(yaml.safe_dump(data), encoding="utf-8")

    def digests(entry: ModelEntry, route: Route) -> str | None:
        return served

    run = RunConfig("openrouter", name)
    return Deps(factory or FlakyFactory(fails=0), load_models(path), load_rules(), load_prompt(), run, digests=digests)


def test_preflight_passes_when_the_served_build_is_the_evaluated_build(tmp_path: Path) -> None:
    factory = FlakyFactory(fails=0)
    preflight(_deps(tmp_path, DIGEST, factory), KEYS)
    assert factory.calls == []


@pytest.mark.parametrize("served", ["openai/gpt-6.2-sol-20270101", None])
def test_preflight_stops_a_new_build_with_the_same_name(tmp_path: Path, served: str | None) -> None:
    with pytest.raises(ConfigError) as error:
        preflight(_deps(tmp_path, served), KEYS)
    assert error.value.code == "model_not_evaluated"
