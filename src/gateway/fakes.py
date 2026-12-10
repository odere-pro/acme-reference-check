from __future__ import annotations

from dataclasses import dataclass, field

from config.schema import ModelEntry, Route
from gateway.ports import ModelClient
from kernel import Code

EMPTY_ANSWER = '{"items": []}'


@dataclass
class FakeModel:
    host: str
    reply: str = EMPTY_ANSWER
    down: bool = False
    received: list[str] = field(default_factory=list)

    def complete(self, text: str, timeout_s: float) -> str:
        self.received.append(text)
        if self.down:
            raise RuntimeError(Code.MODEL_ERROR)
        return self.reply


@dataclass
class FakeFactory:
    reply: str = EMPTY_ANSWER
    down: bool = False
    made: dict[str, FakeModel] = field(default_factory=dict)

    def __call__(self, name: str, entry: ModelEntry, route: Route) -> ModelClient:
        model = FakeModel(route.host, self.reply, self.down)
        self.made[name] = model
        return model
