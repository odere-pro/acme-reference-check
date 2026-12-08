"""The one model door. It refuses unmasked text and hosts off the allowlist, and it stops slow calls."""

from __future__ import annotations

import queue
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol

from config import ModelEntry, ModelsConfig, Route
from privacy import Identity, find_pii

TIME_LIMIT_S = 10.0
CALL_ERRORS = (OSError, RuntimeError, ValueError)


class ModelClient(Protocol):
    host: str

    def complete(self, text: str) -> str: ...


ClientFactory = Callable[[str, ModelEntry, Route], ModelClient]


class GatewayError(Exception):
    code = "gateway_error"

    def __init__(self) -> None:
        super().__init__(self.code)


class GatewayRefused(GatewayError):
    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__()


class PiiRefusedError(GatewayRefused):
    def __init__(self) -> None:
        super().__init__("pii_refused")


class GatewayFailed(GatewayError):
    code = "model_error"


class GatewayTimeout(GatewayError):
    code = "time_out"


@dataclass(frozen=True)
class Reply:
    text: str
    model: str
    route: str


def _run(client: ModelClient, text: str, wait_s: float) -> str:
    box: queue.Queue[tuple[bool, str]] = queue.Queue(maxsize=1)

    def work() -> None:
        try:
            box.put((True, client.complete(text)))
        except CALL_ERRORS:
            box.put((False, ""))

    threading.Thread(target=work, daemon=True).start()
    try:
        good, answer = box.get(timeout=wait_s)
    except queue.Empty:
        raise GatewayTimeout from None
    if not good:
        raise GatewayFailed
    return answer


class Gateway:
    def __init__(self, config: ModelsConfig, factory: ClientFactory, time_limit_s: float = TIME_LIMIT_S) -> None:
        self.config = config
        self.factory = factory
        self.time_limit_s = time_limit_s
        self.allowed_hosts = config.allowed_hosts()

    def call(
        self,
        role: str,
        text: str,
        identity: Identity | None = None,
        chain: str | None = None,
        time_limit_s: float | None = None,
    ) -> Reply:
        """The time limit covers the whole step, all models of the chain included."""
        if find_pii(text, identity):
            raise PiiRefusedError
        limit = self.time_limit_s if time_limit_s is None else min(time_limit_s, self.time_limit_s)
        deadline = time.monotonic() + limit
        for name in self.config.role_models(role, chain):
            entry = self.config.models[name]
            route = self.config.routes[entry.route]
            client = self.factory(name, entry, route)
            if client.host not in self.allowed_hosts:
                raise GatewayRefused("host_refused")
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise GatewayTimeout
            try:
                return Reply(text=_run(client, text, remaining), model=name, route=entry.route)
            except GatewayFailed:
                continue
        raise GatewayFailed
