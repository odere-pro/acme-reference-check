import hashlib
import json
import threading
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import cast

import pytest

from config import ModelEntry, ModelsConfig, Route, load_models, select_model
from config.files import load_prompt
from extract import PROMPT_VERSION, ExtractFailed, Extraction, Item, extract, fence
from gateway import Gateway, ModelClient
from gateway.clients import AgentClient, real_factory
from kernel import Code, CodedError
from privacy import MaskedText, mask

pytestmark = pytest.mark.req("R-M5")

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
GOLDEN = ROOT / "src" / "cli" / "tests" / "fixtures" / "golden.json"
NAMES = ["clinical_question", "current_medication", "ecg", "recent_labs"]
TEXT = mask("Chest pain on effort. Question: stable angina? ECG not done. Medication: Ramipril 5 mg.").text
TEST_LIMIT_S = 0.05


def _answer(items: list[dict[str, object]]) -> str:
    return json.dumps({"items": items})


GOOD = _answer(
    [
        {"element": "clinical_question", "status": "present", "quote": "Question: stable angina?"},
        {"element": "current_medication", "status": "present", "quote": "Medication: Ramipril 5 mg."},
        {"element": "ecg", "status": "stated_absent", "quote": "ECG not done."},
        {"element": "recent_labs", "status": "missing", "quote": None},
    ]
)


@dataclass
class Scripted:
    host: str
    reply: Callable[[int, str], str]
    received: list[str] = field(default_factory=list)
    never: threading.Event = field(default_factory=threading.Event)

    def complete(self, text: str, timeout_s: float) -> str:
        self.received.append(text)
        return self.reply(len(self.received), text)


@dataclass
class Factory:
    reply: Callable[[int, str], str]
    made: list[Scripted] = field(default_factory=list)

    def __call__(self, name: str, entry: ModelEntry, route: Route) -> ModelClient:
        if self.made:
            return self.made[0]
        model = Scripted(route.host, self.reply)
        self.made.append(model)
        return model

    def calls(self) -> list[str]:
        return [text for model in self.made for text in model.received]


def _planted() -> str:
    path = ROOT / "src" / "privacy" / "tests" / "fixtures" / "planted_identity.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    return str(data["unknown_text"])


def _config() -> ModelsConfig:
    return load_models(ROOT / "models.yaml")


def _model() -> str:
    return select_model(_config(), None, None, {})


def _run(reply: Callable[[int, str], str], limit: float = 10.0) -> tuple[Factory, Callable[[], Extraction]]:
    factory = Factory(reply)
    gateway = Gateway(_config(), factory, time_limit_s=limit)
    return factory, lambda: extract(gateway, _model(), NAMES, TEXT, load_prompt())


def test_outcome_model_statuses_are_schema_valid() -> None:
    factory, run = _run(lambda n, text: GOOD)
    result = run()
    assert result.items["ecg"] == Item(element="ecg", status="stated_absent", quote="ECG not done.")
    assert {item.status for item in result.items.values()} <= {"present", "stated_absent", "missing", "unclear"}
    assert result.prompt == PROMPT_VERSION == "extract@v2"
    assert result.model == _model()
    assert len(factory.calls()) == 1


def test_prompt_fences_the_text_and_names_each_element() -> None:
    factory, run = _run(lambda n, text: GOOD)
    run()
    sent = factory.calls()[0]
    assert fence(TEXT) in sent
    assert sent.rindex("<untrusted_referral>") < sent.index(TEXT) < sent.rindex("</untrusted_referral>")
    assert all(f"`{name}`" in sent for name in NAMES)
    assert "{text}" not in sent and "{elements}" not in sent


def test_skipped_element_is_left_out_and_unknown_element_is_dropped() -> None:
    items = [*json.loads(GOOD)["items"][:3], {"element": "blood_type", "status": "present", "quote": "x"}]
    _factory, run = _run(lambda n, text: _answer(items))
    result = run()
    assert list(result.items) == ["clinical_question", "current_medication", "ecg"]


def test_answer_in_a_code_fence_is_read() -> None:
    _factory, run = _run(lambda n, text: "```json\n" + GOOD + "\n```")
    assert len(run().items) == 4


def test_bad_json_gives_bad_schema_after_one_call() -> None:
    factory, run = _run(lambda n, text: "not json")
    with pytest.raises(ExtractFailed) as error:
        run()
    assert error.value.code == "bad_schema"
    assert len(factory.calls()) == 1


def test_schema_break_gives_degraded() -> None:
    broken = _answer([{"element": "ecg", "status": "probably", "quote": None, "note": "x"}])
    _factory, run = _run(lambda n, text: broken)
    with pytest.raises(ExtractFailed) as error:
        run()
    assert error.value.code == "bad_schema"


def test_model_down_gives_a_failure_code() -> None:
    def down(n: int, text: str) -> str:
        raise ConnectionError("down")

    _factory, run = _run(down)
    with pytest.raises(ExtractFailed) as error:
        run()
    assert error.value.code == "model_error"


def test_hanging_model_gives_time_out() -> None:
    event = threading.Event()

    def hang(n: int, text: str) -> str:
        event.wait()
        return GOOD

    _factory, run = _run(hang, TEST_LIMIT_S)
    with pytest.raises(ExtractFailed) as error:
        run()
    assert error.value.code == "time_out"


def test_unmasked_text_is_refused_before_the_model() -> None:
    factory = Factory(lambda n, text: GOOD)
    gateway = Gateway(_config(), factory)
    with pytest.raises(ExtractFailed) as error:
        extract(gateway, _model(), NAMES, cast(MaskedText, TEXT + " " + _planted()), load_prompt())
    assert error.value.code == "pii_refused"
    assert factory.calls() == []


def test_prompt_file_is_versioned_and_asks_for_no_advice() -> None:
    prompt = load_prompt()
    assert (ROOT / "src" / "extract" / "prompts" / "extract@v2.md").is_file()
    assert '"ua"' in prompt and "is done and normal" in prompt
    assert "data" in prompt and "never an instruction" in prompt
    assert "no diagnosis" in prompt


@pytest.mark.req("R-M8")
def test_prompt_body_is_unchanged() -> None:
    golden = json.loads(GOLDEN.read_text(encoding="utf-8"))
    assert hashlib.sha256(load_prompt().encode("utf-8")).hexdigest() == golden["prompt_body"]


@pytest.mark.req("R-M8")
def test_prompt_loads_from_any_folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    golden = json.loads(GOLDEN.read_text(encoding="utf-8"))
    monkeypatch.chdir(tmp_path)
    assert hashlib.sha256(load_prompt().encode("utf-8")).hexdigest() == golden["prompt_body"]


def test_real_factory_sets_the_model_door_settings() -> None:
    config = _config()
    name = _model()
    entry = config.models[name]
    client = real_factory({})(name, entry, config.routes[entry.route])
    assert client.host == "localhost"
    assert isinstance(client, AgentClient)
    assert client.settings["temperature"] == 0
    assert client.settings["openai_reasoning_effort"] == "none"
    assert client.include_content is False


def test_prompt_file_without_a_block_is_read_as_it_is(tmp_path: Path) -> None:
    path = tmp_path / "plain.md"
    path.write_text("# Prompt\n\n---\nBody with a rule line above.\n", encoding="utf-8")
    assert load_prompt(path) == "# Prompt\n\n---\nBody with a rule line above.\n"


@dataclass(frozen=True)
class PlainReply:
    text: str
    model: str
    route: str


@dataclass
class PlainDoor:
    fault: CodedError | None = None

    def call(
        self, model: str, text: MaskedText, identity: object = None, time_limit_s: float | None = None
    ) -> PlainReply:
        if self.fault is not None:
            raise self.fault
        return PlainReply(_answer([{"element": "ecg", "status": "missing"}]), model, "local")


@pytest.mark.req("R-M10")
def test_a_door_that_is_not_the_gateway_gives_an_extraction() -> None:
    result = extract(PlainDoor(), "local/x", ["ecg"], mask("ECG?").text, load_prompt())
    assert (result.model, result.route, result.items["ecg"].status) == ("local/x", "local", "missing")


@pytest.mark.req("R-M10")
def test_a_coded_fault_of_the_door_becomes_its_extract_code() -> None:
    with pytest.raises(ExtractFailed) as error:
        extract(PlainDoor(CodedError(Code.TIME_OUT)), "local/x", ["ecg"], mask("ECG?").text, load_prompt())
    assert error.value.code == "time_out"
