from pathlib import Path
from typing import Any

import pytest
import yaml

from config import (
    DEFAULT_PROVIDER,
    Checklist,
    ConfigError,
    ModelsConfig,
    breaker_policy,
    fallback_model,
    load_checklist,
    load_models,
    require_eval,
    retry_policy,
    select_model,
)
from resilience import BreakerPolicy, RetryPolicy

pytestmark = pytest.mark.req("R-M5")

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
MODELS = ROOT / "models.yaml"
CHECKLIST_DATA: dict[str, Any] = {
    "schema": "refcheck-checklist",
    "version": "cardiology-v1",
    "specialty": "cardiology",
    "elements": [
        {"element": "clinical_question", "required": True, "record": "none", "absent_ok": False},
        {"element": "current_medication", "required": True, "record": "medication", "absent_ok": True},
        {"element": "ecg", "required": True, "record": "none", "absent_ok": True},
        {
            "element": "recent_labs",
            "required": True,
            "record": "lab",
            "max_lab_age_days": 90,
            "codes": ["2093-3", "718-7"],
            "absent_ok": False,
        },
    ],
}


def _write(tmp_path: Path, name: str, data: object) -> Path:
    path = tmp_path / name
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    return path


def _models_data() -> dict[str, Any]:
    data: dict[str, Any] = yaml.safe_load(MODELS.read_text(encoding="utf-8"))
    return data


def test_repo_models_file_loads() -> None:
    config = load_models(MODELS)
    assert isinstance(config, ModelsConfig)
    assert config.routes["local"].default_model in config.models
    assert config.routes["openrouter"].default_model is None


def test_empty_selection_gives_the_local_default_model() -> None:
    config = load_models(MODELS)
    assert select_model(config, None, None, {}) == config.routes[DEFAULT_PROVIDER].default_model
    assert select_model(config, " ", "", {}) == config.routes["local"].default_model


def test_a_listed_local_model_can_be_selected() -> None:
    config = load_models(MODELS)
    local = [name for name, entry in config.models.items() if entry.route == "local"]
    assert select_model(config, "local", local[-1], {}) == local[-1]


def test_allowed_hosts_come_from_the_routes() -> None:
    config = load_models(MODELS)
    assert config.allowed_hosts() == frozenset({"localhost", "openrouter.ai"})
    assert config.host_of(select_model(config, None, None, {})) == "localhost"


def test_unknown_field_in_models_file_fails(tmp_path: Path) -> None:
    data = _models_data()
    data["routes"]["local"]["temprature"] = 0
    with pytest.raises(ConfigError) as error:
        load_models(_write(tmp_path, "models.yaml", data))
    assert error.value.code == "bad_config"
    assert "routes.local.temprature" in error.value.fields


def test_an_old_roles_block_fails_the_load(tmp_path: Path) -> None:
    data = {**_models_data(), "roles": {"extract": {"primary": "x"}}}
    with pytest.raises(ConfigError) as error:
        load_models(_write(tmp_path, "models.yaml", data))
    assert "roles" in error.value.fields


def test_unknown_field_in_a_model_entry_fails(tmp_path: Path) -> None:
    data = _models_data()
    first = next(iter(data["models"]))
    data["models"][first]["api_key"] = "test-value"
    with pytest.raises(ConfigError) as error:
        load_models(_write(tmp_path, "models.yaml", data))
    assert "test-value" not in str(error.value)


def test_default_model_that_is_not_listed_fails(tmp_path: Path) -> None:
    data = _models_data()
    data["routes"]["local"]["default_model"] = "nowhere/no-model"
    with pytest.raises(ConfigError) as error:
        load_models(_write(tmp_path, "models.yaml", data))
    assert error.value.fields == ("routes.local.default_model",)


def test_default_model_on_another_route_fails(tmp_path: Path) -> None:
    data = _models_data()
    remote = next(name for name, entry in data["models"].items() if entry["route"] == "openrouter")
    data["routes"]["local"]["default_model"] = remote
    with pytest.raises(ConfigError) as error:
        load_models(_write(tmp_path, "models.yaml", data))
    assert error.value.fields == ("routes.local.default_model",)


def test_model_with_an_unknown_route_fails(tmp_path: Path) -> None:
    data = _models_data()
    first = next(iter(data["models"]))
    data["models"][first]["route"] = "no-route"
    with pytest.raises(ConfigError):
        load_models(_write(tmp_path, "models.yaml", data))


def test_checklist_loads_in_checklist_order(tmp_path: Path) -> None:
    checklist = load_checklist(_write(tmp_path, "cardiology.yaml", CHECKLIST_DATA))
    assert isinstance(checklist, Checklist)
    assert checklist.names() == ["clinical_question", "current_medication", "ecg", "recent_labs"]
    assert checklist.elements[3].max_lab_age_days == 90


def test_unknown_field_in_checklist_fails(tmp_path: Path) -> None:
    data = {**CHECKLIST_DATA, "elements": [*CHECKLIST_DATA["elements"], {**CHECKLIST_DATA["elements"][0]}]}
    data["elements"][-1] = {**data["elements"][-1], "element": "history", "weight": 2}
    with pytest.raises(ConfigError) as error:
        load_checklist(_write(tmp_path, "cardiology.yaml", data))
    assert error.value.code == "bad_checklist"


def test_lab_element_without_a_maximum_age_fails(tmp_path: Path) -> None:
    lab = {k: v for k, v in CHECKLIST_DATA["elements"][3].items() if k != "max_lab_age_days"}
    data = {**CHECKLIST_DATA, "elements": [*CHECKLIST_DATA["elements"][:3], lab]}
    with pytest.raises(ConfigError):
        load_checklist(_write(tmp_path, "cardiology.yaml", data))


def test_duplicate_element_fails(tmp_path: Path) -> None:
    data = {**CHECKLIST_DATA, "elements": [*CHECKLIST_DATA["elements"], CHECKLIST_DATA["elements"][0]]}
    with pytest.raises(ConfigError):
        load_checklist(_write(tmp_path, "cardiology.yaml", data))


def test_missing_or_broken_file_gives_a_code(tmp_path: Path) -> None:
    with pytest.raises(ConfigError) as missing:
        load_checklist(tmp_path / "none.yaml")
    assert missing.value.code == "bad_checklist"
    broken = tmp_path / "broken.yaml"
    broken.write_text("schema: [unclosed", encoding="utf-8")
    with pytest.raises(ConfigError) as bad:
        load_models(broken)
    assert bad.value.code == "bad_config"


def test_the_code_names_no_model() -> None:
    data = _models_data()
    names = set(data["models"]) | {entry["id"] for entry in data["models"].values()}
    src = ROOT / "src"
    files = [p for p in src.rglob("*.py") if "tests" not in p.relative_to(src).parts]
    assert files
    sources = [p.read_text(encoding="utf-8") for p in files]
    assert not [name for name in names if any(name in source for source in sources)]


@pytest.mark.req("R-M9")
def test_unknown_provider_stops_the_start() -> None:
    with pytest.raises(ConfigError) as error:
        select_model(load_models(MODELS), "no-route", None, {})
    assert (error.value.code, error.value.fields) == ("bad_config", ("routes",))
    assert "no-route" not in str(error.value)


@pytest.mark.req("R-M9")
def test_openrouter_without_a_model_stops_the_start() -> None:
    with pytest.raises(ConfigError) as error:
        select_model(load_models(MODELS), "openrouter", None, {"ROUTER_API_KEY": "test-router-key"})
    assert (error.value.code, error.value.fields) == ("model_missing", ("routes.openrouter.default_model",))


@pytest.mark.req("R-M9")
@pytest.mark.parametrize("key", [None, "", "  "])
def test_openrouter_without_a_key_stops_the_start(key: str | None) -> None:
    config = load_models(MODELS)
    remote = next(name for name, entry in config.models.items() if entry.route == "openrouter")
    env = {} if key is None else {"ROUTER_API_KEY": key}
    with pytest.raises(ConfigError) as error:
        select_model(config, "openrouter", remote, env)
    assert (error.value.code, error.value.fields) == ("key_missing", ("routes.openrouter.key_env",))


@pytest.mark.req("R-M9")
def test_openrouter_with_a_key_and_a_listed_model_passes() -> None:
    config = load_models(MODELS)
    remote = next(name for name, entry in config.models.items() if entry.route == "openrouter")
    assert select_model(config, "openrouter", remote, {"ROUTER_API_KEY": "test-router-key"}) == remote


@pytest.mark.req("R-M9")
def test_unlisted_model_stops_the_start() -> None:
    with pytest.raises(ConfigError) as error:
        select_model(load_models(MODELS), "local", "local/not-listed", {})
    assert (error.value.code, error.value.fields) == ("bad_config", ("models",))
    assert "not-listed" not in str(error.value)


@pytest.mark.req("R-M9")
def test_model_of_another_route_stops_the_start() -> None:
    config = load_models(MODELS)
    local = config.routes["local"].default_model
    with pytest.raises(ConfigError) as error:
        select_model(config, "openrouter", local, {"ROUTER_API_KEY": "test-router-key"})
    assert (error.value.code, error.value.fields) == ("bad_config", ("models",))


PROMPT = "extract@v1"


def _remote(config: ModelsConfig) -> str:
    return next(name for name, entry in config.models.items() if entry.route == "openrouter")


def _with_eval(tmp_path: Path, value: dict[str, str] | None) -> tuple[ModelsConfig, str]:
    data = _models_data()
    name = next(n for n, entry in data["models"].items() if entry["route"] == "openrouter")
    if value is None:
        data["models"][name].pop("eval", None)
    else:
        data["models"][name]["eval"] = {"model": data["models"][name]["id"], **value}
    return load_models(_write(tmp_path, "models.yaml", data)), name


@pytest.mark.req("R-M9")
def test_each_openrouter_model_in_the_repo_passed_the_eval_on_the_current_prompt() -> None:
    config = load_models(MODELS)
    remote = [entry for entry in config.models.values() if entry.route == "openrouter"]
    assert remote
    for entry in remote:
        assert entry.eval is not None
        assert (entry.eval.result, entry.eval.prompt, entry.eval.model) == ("pass", PROMPT, entry.id)


@pytest.mark.req("R-M9")
@pytest.mark.parametrize(
    "value",
    [
        None,
        {"result": "fail", "prompt": PROMPT, "source": "test"},
        {"result": "pass", "prompt": "extract@v0", "source": "test"},
        {"model": "other/model", "result": "pass", "prompt": PROMPT, "source": "test"},
    ],
)
def test_openrouter_model_without_a_passing_eval_stops_the_start(tmp_path: Path, value: dict[str, str] | None) -> None:
    config, name = _with_eval(tmp_path, value)
    with pytest.raises(ConfigError) as error:
        require_eval(config, name, PROMPT)
    assert (error.value.code, error.value.fields) == ("model_not_evaluated", ("models",))
    assert name not in str(error.value)


@pytest.mark.req("R-M9")
def test_local_model_needs_no_eval_record(tmp_path: Path) -> None:
    data = _models_data()
    local = data["routes"]["local"]["default_model"]
    data["models"][local].pop("eval", None)
    config = load_models(_write(tmp_path, "models.yaml", data))
    require_eval(config, local, PROMPT)
    assert config.models[local].eval is None


@pytest.mark.req("R-M9")
def test_openrouter_model_falls_back_to_the_local_default() -> None:
    config = load_models(MODELS)
    assert fallback_model(config, _remote(config)) == config.routes["local"].default_model


@pytest.mark.req("R-M9")
def test_local_model_has_no_fallback() -> None:
    config = load_models(MODELS)
    assert fallback_model(config, select_model(config, None, None, {})) is None


@pytest.mark.req("R-M9")
def test_a_file_without_a_local_route_has_no_fallback() -> None:
    config = load_models(ROOT / "models.production.yaml")
    assert fallback_model(config, select_model(config, "ai_gateway", None, {"AI_GATEWAY_API_KEY": "k"})) is None


@pytest.mark.req("R-M10")
def test_unknown_eval_result_fails_the_load(tmp_path: Path) -> None:
    with pytest.raises(ConfigError) as error:
        _with_eval(tmp_path, {"result": "great", "prompt": PROMPT, "source": "test"})
    assert error.value.code == "bad_config"


@pytest.mark.req("R-M10")
def test_model_name_with_free_text_fails_the_load(tmp_path: Path) -> None:
    raw = yaml.safe_load(MODELS.read_text(encoding="utf-8"))
    raw["models"]["local model with spaces"] = raw["models"][raw["routes"]["local"]["default_model"]]
    path = tmp_path / "models.yaml"
    path.write_text(yaml.safe_dump(raw), encoding="utf-8")
    with pytest.raises(ConfigError) as error:
        load_models(path)
    assert error.value.code == "bad_config"


@pytest.mark.req("R-M12")
def test_checklist_element_loads_its_terms(tmp_path: Path) -> None:
    ecg = {**CHECKLIST_DATA["elements"][2], "terms": ["ECG", "EKG"]}
    data = {**CHECKLIST_DATA, "elements": [*CHECKLIST_DATA["elements"][:2], ecg, CHECKLIST_DATA["elements"][3]]}
    checklist = load_checklist(_write(tmp_path, "cardiology.yaml", data))
    assert checklist.elements[2].terms == ("ECG", "EKG")
    assert checklist.elements[0].terms == ()


@pytest.mark.req("R-M12")
@pytest.mark.parametrize("terms", [[""], ["   "], ["ECG", "ecg"]])
def test_blank_or_repeated_term_fails(tmp_path: Path, terms: list[str]) -> None:
    ecg = {**CHECKLIST_DATA["elements"][2], "terms": terms}
    data = {**CHECKLIST_DATA, "elements": [*CHECKLIST_DATA["elements"][:2], ecg, CHECKLIST_DATA["elements"][3]]}
    with pytest.raises(ConfigError) as error:
        load_checklist(_write(tmp_path, "cardiology.yaml", data))
    assert error.value.code == "bad_checklist"


@pytest.mark.req("R-M9")
def test_the_resilience_block_gives_the_retry_policy() -> None:
    assert retry_policy(load_models(MODELS)) == RetryPolicy(tries=3, base_s=0.5, factor=2, cap_s=2, min_try_s=1)


GOOD_RETRY = {"tries": 3, "base_s": 0.5, "factor": 2, "cap_s": 2, "min_try_s": 1}


@pytest.mark.req("R-M9")
def test_the_resilience_block_gives_the_breaker_policy() -> None:
    assert breaker_policy(load_models(MODELS)) == BreakerPolicy(faults=3, cool_s=30)


BREAKER = {"faults": 3, "cool_s": 30}


@pytest.mark.req("R-M9")
@pytest.mark.parametrize(
    ("block", "field"),
    [
        ({"retry": {**GOOD_RETRY, "jitter": 1}, "breaker": BREAKER}, "resilience.retry.jitter"),
        (
            {"retry": {"tries": 3, "base_s": 0.5, "factor": 2, "cap_s": 2}, "breaker": BREAKER},
            "resilience.retry.min_try_s",
        ),
        ({"retry": {**GOOD_RETRY, "tries": "3"}, "breaker": BREAKER}, "resilience.retry.tries"),
        ({"retry": {**GOOD_RETRY, "tries": 0}, "breaker": BREAKER}, "resilience.retry"),
        ({"retry": {**GOOD_RETRY, "factor": 0.5}, "breaker": BREAKER}, "resilience.retry"),
        ({"retry": GOOD_RETRY}, "resilience.breaker"),
        ({"retry": GOOD_RETRY, "breaker": {**BREAKER, "half_open": 1}}, "resilience.breaker.half_open"),
        ({"retry": GOOD_RETRY, "breaker": {**BREAKER, "faults": 0}}, "resilience.breaker"),
        ({"retry": GOOD_RETRY, "breaker": {**BREAKER, "cool_s": 0}}, "resilience.breaker"),
        (None, "resilience"),
    ],
)
def test_a_bad_resilience_block_fails_the_load(tmp_path: Path, block: dict[str, Any] | None, field: str) -> None:
    data = _models_data()
    data = {**data, "resilience": block} if block is not None else {k: v for k, v in data.items() if k != "resilience"}
    with pytest.raises(ConfigError) as error:
        load_models(_write(tmp_path, "models.yaml", data))
    assert error.value.code == "bad_config"
    assert field in error.value.fields


def _drop_a_model(config: ModelsConfig) -> None:
    del config.models[next(iter(config.models))]  # type: ignore[attr-defined]


def _add_a_route(config: ModelsConfig) -> None:
    config.routes["extra"] = config.routes["local"]  # type: ignore[index]


def _turn_off_zdr(config: ModelsConfig) -> None:
    config.routes["openrouter"].provider["zdr"] = False  # type: ignore[index]


def _change_a_setting(config: ModelsConfig) -> None:
    next(iter(config.models.values())).settings["temperature"] = 2  # type: ignore[index]


@pytest.mark.parametrize("change", [_drop_a_model, _add_a_route, _turn_off_zdr, _change_a_setting])
def test_the_loaded_models_config_is_read_only(change: Any) -> None:
    config = load_models(MODELS)
    with pytest.raises(TypeError):
        change(config)
    assert load_models(MODELS) == config
