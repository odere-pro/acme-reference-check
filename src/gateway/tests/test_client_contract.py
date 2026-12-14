from collections.abc import Callable
from pathlib import Path

import httpx
import pytest

from config import ModelEntry, Route, load_models
from gateway import Completion, Gateway, GatewayFailed, ModelClient
from gateway.clients import AgentClient
from gateway.fakes import FakeModel
from privacy import mask

pytestmark = pytest.mark.req("R-M9")

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
ANSWER = '{"items": []}'
CLEAN = mask("Question: stable angina?").text


def _reply(status: int) -> httpx.Response:
    if status != 200:
        return httpx.Response(status, json={"error": {"message": "fake fault"}})
    message = {"role": "assistant", "content": ANSWER}
    choice = {"index": 0, "finish_reason": "stop", "message": message}
    usage = {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2}
    return httpx.Response(
        200,
        json={
            "id": "c-1",
            "object": "chat.completion",
            "created": 0,
            "model": "m",
            "choices": [choice],
            "usage": usage,
        },
    )


def _local() -> tuple[str, ModelEntry, Route]:
    config = load_models(ROOT / "models.yaml")
    name = next(name for name, entry in config.models.items() if entry.route == "local")
    entry = config.models[name]
    return name, entry, config.routes[entry.route]


def _real(down: bool) -> ModelClient:
    _name, entry, route = _local()
    transport = httpx.MockTransport(lambda request: _reply(400 if down else 200))
    return AgentClient(entry, route, {}, http_client=httpx.AsyncClient(transport=transport))


def _fake(down: bool) -> ModelClient:
    return FakeModel(_local()[2].host, ANSWER, down)


CLIENTS: dict[str, Callable[[bool], ModelClient]] = {"real": _real, "fake": _fake}


@pytest.mark.parametrize("kind", sorted(CLIENTS))
def test_a_client_states_the_host_of_its_route_and_gives_the_answer(kind: str) -> None:
    client = CLIENTS[kind](False)
    assert client.host == _local()[2].host
    answer = client.complete(CLEAN, 5.0)
    assert (answer.text if isinstance(answer, Completion) else answer) == ANSWER


@pytest.mark.parametrize("kind", sorted(CLIENTS))
def test_a_down_model_gives_model_error_through_the_gateway(kind: str) -> None:
    name, _entry, _route = _local()
    client = CLIENTS[kind](True)
    with pytest.raises(GatewayFailed) as error:
        Gateway(load_models(ROOT / "models.yaml"), lambda *_: client).call(name, CLEAN)
    assert error.value.code == "model_error"
