from pathlib import Path
from typing import Any

import pytest
import yaml

from config import Checklist, ConfigError, ModelsConfig, load_checklist, load_models, require_keys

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
    assert config.roles["extract"].primary in config.models
    assert config.defaults.temperature == 0


def test_role_order_starts_with_the_primary_model() -> None:
    config = load_models(MODELS)
    extract = config.roles["extract"]
    assert config.role_models("extract") == [extract.primary]
    assert config.role_models("extract", chain="1") == extract.chains["1"].models


def test_allowed_hosts_come_from_the_routes() -> None:
    config = load_models(MODELS)
    assert config.allowed_hosts() == frozenset({"localhost", "openrouter.ai"})
    assert config.host_of(config.roles["extract"].primary) == "localhost"


def test_unknown_field_in_models_file_fails(tmp_path: Path) -> None:
    data = _models_data()
    data["defaults"]["temprature"] = 0
    with pytest.raises(ConfigError) as error:
        load_models(_write(tmp_path, "models.yaml", data))
    assert error.value.code == "bad_config"
    assert "defaults.temprature" in error.value.fields


def test_unknown_field_in_a_model_entry_fails(tmp_path: Path) -> None:
    data = _models_data()
    first = next(iter(data["models"]))
    data["models"][first]["api_key"] = "test-value"
    with pytest.raises(ConfigError) as error:
        load_models(_write(tmp_path, "models.yaml", data))
    assert "test-value" not in str(error.value)


def test_role_with_an_unknown_model_fails(tmp_path: Path) -> None:
    data = _models_data()
    data["roles"]["extract"]["primary"] = "nowhere/no-model"
    with pytest.raises(ConfigError) as error:
        load_models(_write(tmp_path, "models.yaml", data))
    assert error.value.fields == ("roles.extract",)


def test_model_with_an_unknown_route_fails(tmp_path: Path) -> None:
    data = _models_data()
    first = next(iter(data["models"]))
    data["models"][first]["route"] = "no-route"
    with pytest.raises(ConfigError):
        load_models(_write(tmp_path, "models.yaml", data))


def test_unknown_role_gives_a_config_error() -> None:
    with pytest.raises(ConfigError):
        load_models(MODELS).role_models("no-role")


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
def test_missing_route_key_stops_the_start() -> None:
    config = load_models(ROOT / "models.yaml")
    with pytest.raises(ConfigError) as error:
        require_keys(config, "extract", "1", {})
    assert (error.value.code, error.value.fields) == ("key_missing", ("routes.openrouter.key_env",))


@pytest.mark.req("R-M9")
def test_local_route_needs_no_key_and_a_set_key_passes() -> None:
    config = load_models(ROOT / "models.yaml")
    checks = [(None, {}), ("1", {"ROUTER_API_KEY": "test-router-key"})]
    refused = []
    for chain, env in checks:
        try:
            require_keys(config, "extract", chain, env)
        except ConfigError as error:
            refused.append(error.code)
    assert refused == []


@pytest.mark.req("R-M9")
def test_switch_times_come_from_the_chain() -> None:
    config = load_models(ROOT / "models.yaml")
    assert config.switch_times("extract", "1") == config.roles["extract"].chains["1"].switch_after_s
    assert config.switch_times("extract") == []


@pytest.mark.req("R-M9")
@pytest.mark.parametrize("times", [[0, 3], [-1, 3], [4, 3, 2]])
def test_bad_switch_times_fail_the_load(tmp_path: Path, times: list[float]) -> None:
    raw = yaml.safe_load(MODELS.read_text(encoding="utf-8"))
    raw["roles"]["extract"]["chains"]["1"]["switch_after_s"] = times
    path = tmp_path / "models.yaml"
    path.write_text(yaml.safe_dump(raw), encoding="utf-8")
    with pytest.raises(ConfigError) as error:
        load_models(path)
    assert error.value.code == "bad_config"


@pytest.mark.req("R-M10")
def test_model_name_with_free_text_fails_the_load(tmp_path: Path) -> None:
    raw = yaml.safe_load(MODELS.read_text(encoding="utf-8"))
    raw["models"]["local model with spaces"] = raw["models"][raw["roles"]["extract"]["primary"]]
    path = tmp_path / "models.yaml"
    path.write_text(yaml.safe_dump(raw), encoding="utf-8")
    with pytest.raises(ConfigError) as error:
        load_models(path)
    assert error.value.code == "bad_config"
