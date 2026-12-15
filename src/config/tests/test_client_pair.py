from pathlib import Path

import pytest
import yaml

from config import ConfigError, load_models

pytestmark = pytest.mark.req("R-M4")

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())


def _write(tmp_path: Path, pair: dict[str, str]) -> Path:
    data = yaml.safe_load((ROOT / "models.production.yaml").read_text(encoding="utf-8"))
    data["routes"]["ai_gateway"].update(pair)
    path = tmp_path / "models.yaml"
    path.write_text(yaml.safe_dump(data), encoding="utf-8")
    return path


def _files(tmp_path: Path) -> dict[str, str]:
    cert, key = tmp_path / "client.pem", tmp_path / "client.key"
    cert.write_text("synthetic\n", encoding="utf-8")
    key.write_text("synthetic\n", encoding="utf-8")
    return {"client_cert": str(cert), "client_key": str(key)}


def test_the_production_route_has_no_client_pair_by_default() -> None:
    route = load_models(ROOT / "models.production.yaml").routes["ai_gateway"]
    assert route.client_pair is None


def test_a_route_with_both_files_loads_its_pair(tmp_path: Path) -> None:
    pair = _files(tmp_path)
    route = load_models(_write(tmp_path, pair)).routes["ai_gateway"]
    assert route.client_pair == (pair["client_cert"], pair["client_key"])


@pytest.mark.parametrize("field", ["client_cert", "client_key"])
def test_a_missing_file_stops_the_start_with_bad_config(tmp_path: Path, field: str) -> None:
    pair = {**_files(tmp_path), field: str(tmp_path / "gone.pem")}
    with pytest.raises(ConfigError) as error:
        load_models(_write(tmp_path, pair))
    assert (error.value.code, error.value.fields) == ("bad_config", (f"routes.ai_gateway.{field}",))


@pytest.mark.parametrize("field", ["client_cert", "client_key"])
def test_one_half_of_the_pair_stops_the_start_with_bad_config(tmp_path: Path, field: str) -> None:
    pair = {field: _files(tmp_path)[field]}
    with pytest.raises(ConfigError) as error:
        load_models(_write(tmp_path, pair))
    assert error.value.code == "bad_config"
