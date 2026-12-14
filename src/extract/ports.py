from __future__ import annotations

from typing import Protocol

from privacy import Identity, MaskedText


class ModelReply(Protocol):
    @property
    def text(self) -> str: ...

    @property
    def model(self) -> str: ...

    @property
    def route(self) -> str: ...


class ModelDoor(Protocol):
    def call(
        self, model: str, text: MaskedText, identity: Identity | None = None, time_limit_s: float | None = None
    ) -> ModelReply: ...
