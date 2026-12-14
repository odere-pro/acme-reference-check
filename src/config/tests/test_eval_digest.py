from pathlib import Path
from typing import Any

import pytest
import yaml

from config import ConfigError, ModelEntry, ModelsConfig, Route, RunConfig, load_models, require_eval, validate_run

pytestmark = pytest.mark.req("R-M11")

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
PROMPT = "extract@v1"
DIGEST = "sha256-build-1"
KEYS = {"ROUTER_API_KEY": "test-router-key"}


def _config(tmp_path: Path, digest: str | None) -> tuple[ModelsConfig, str]:
    data: dict[str, Any] = yaml.safe_load((ROOT / "models.yaml").read_text(encoding="utf-8"))
    name = next(n for n, entry in data["models"].items() if entry["route"] == "openrouter")
    record = {"model": data["models"][name]["id"], "result": "pass", "prompt": PROMPT, "source": "test"}
    data["models"][name]["eval"] = record if digest is None else {**record, "digest": digest}
    path = tmp_path / "models.yaml"
    path.write_text(yaml.safe_dump(data), encoding="utf-8")
    return load_models(path), name


def _served(value: str | None) -> Any:
    def source(entry: ModelEntry, route: Route) -> str | None:
        return value

    return source


def test_the_digest_of_the_record_and_of_the_served_build_must_be_equal(tmp_path: Path) -> None:
    config, name = _config(tmp_path, DIGEST)
    require_eval(config, name, PROMPT, DIGEST)
    with pytest.raises(ConfigError) as error:
        require_eval(config, name, PROMPT, "sha256-build-2")
    assert (error.value.code, error.value.fields) == ("model_not_evaluated", ("models",))


@pytest.mark.parametrize(("record", "served"), [(None, DIGEST), (DIGEST, None), (None, None)])
def test_a_missing_digest_stops_the_start(tmp_path: Path, record: str | None, served: str | None) -> None:
    config, name = _config(tmp_path, record)
    with pytest.raises(ConfigError) as error:
        require_eval(config, name, PROMPT, served)
    assert error.value.code == "model_not_evaluated"
    assert DIGEST not in str(error.value)


def test_validate_run_asks_the_digest_source_for_the_served_build(tmp_path: Path) -> None:
    config, name = _config(tmp_path, DIGEST)
    run = RunConfig("openrouter", name)
    validate_run(config, run, KEYS, PROMPT, _served(DIGEST))
    with pytest.raises(ConfigError):
        validate_run(config, run, KEYS, PROMPT, _served("sha256-new-weights"))
    with pytest.raises(ConfigError):
        validate_run(config, run, KEYS, PROMPT)


def test_the_local_route_never_asks_for_a_digest() -> None:
    config = load_models(ROOT / "models.yaml")
    local = config.routes["local"].default_model
    assert local is not None

    def refuse(entry: ModelEntry, route: Route) -> str | None:
        raise AssertionError(route.kind)

    validate_run(config, RunConfig("local", local), {}, PROMPT, refuse)


def test_a_digest_that_is_not_a_token_is_refused(tmp_path: Path) -> None:
    with pytest.raises(ConfigError) as error:
        _config(tmp_path, "build one; rm")
    assert error.value.code == "bad_config"
