import json
from collections.abc import Callable
from pathlib import Path
from typing import cast

import pytest

from config import load_models
from extract import ExtractFailed, ModelDoor, extract
from extract.fakes import FakeDoor
from gateway import Gateway
from gateway.fakes import FakeFactory
from privacy import Identity, MaskedText, mask

pytestmark = pytest.mark.req("R-M5")

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
FIXTURE = ROOT / "src" / "privacy" / "tests" / "fixtures" / "planted_identity.json"
TEMPLATE = "Find {elements}.\n{text}"


def _model() -> str:
    config = load_models(ROOT / "models.yaml")
    return next(name for name, entry in config.models.items() if entry.route == "local")


def _gateway() -> ModelDoor:
    return Gateway(load_models(ROOT / "models.yaml"), FakeFactory())


DOORS: dict[str, Callable[[], ModelDoor]] = {"gateway": _gateway, "fake": FakeDoor}


def _planted() -> tuple[MaskedText, Identity]:
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))
    raw = data["identity"]
    identity = Identity(tuple(raw["names"]), tuple(raw["pnrs"]), tuple(raw["phones"]), tuple(raw["addresses"]))
    return cast(MaskedText, str(data["text"])), identity


@pytest.mark.parametrize("kind", sorted(DOORS))
def test_a_clean_text_gives_an_extraction_from_the_asked_model(kind: str) -> None:
    found = extract(DOORS[kind](), _model(), ["ecg"], mask("Question: stable angina?").text, TEMPLATE)
    assert (found.model, found.route, found.items) == (_model(), "local", {})


@pytest.mark.parametrize("kind", sorted(DOORS))
def test_a_text_with_a_known_name_is_refused_with_pii_refused(kind: str) -> None:
    text, identity = _planted()
    with pytest.raises(ExtractFailed) as error:
        extract(DOORS[kind](), _model(), ["ecg"], text, TEMPLATE, identity)
    assert error.value.code == "pii_refused"
