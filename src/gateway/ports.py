from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol

from config.schema import ModelEntry, Route


@dataclass(frozen=True)
class Completion:
    text: str
    in_tokens: int = 0
    out_tokens: int = 0


class ModelClient(Protocol):
    host: str

    def complete(self, text: str, timeout_s: float) -> str | Completion: ...


ClientFactory = Callable[[str, ModelEntry, Route], ModelClient]
