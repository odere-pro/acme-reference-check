"""The one model door. It refuses unmasked text and hosts off the allowlist and stops slow calls."""

from __future__ import annotations

import queue
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol

from opentelemetry import trace

from config import ModelEntry, ModelsConfig, Route
from observe import event
from privacy import Identity, find_pii

TIME_LIMIT_S = 10.0
REMOTE_SHARE = 0.6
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


def _ms(started: float) -> int:
    return int((time.monotonic() - started) * 1000)


class Gateway:
    def __init__(
        self,
        config: ModelsConfig,
        factory: ClientFactory,
        time_limit_s: float = TIME_LIMIT_S,
        tracer_provider: trace.TracerProvider | None = None,
    ) -> None:
        self.config = config
        self.factory = factory
        self.time_limit_s = time_limit_s
        self.allowed_hosts = config.allowed_hosts()
        self.tracer = trace.get_tracer("refgap.gateway", tracer_provider=tracer_provider)

    def call(self, model: str, text: str, identity: Identity | None = None, time_limit_s: float | None = None) -> Reply:
        """One call to the selected model. A caller can lower the 10 s limit, never raise it."""
        if find_pii(text, identity):
            raise PiiRefusedError
        limit = self.time_limit_s if time_limit_s is None else min(time_limit_s, self.time_limit_s)
        if limit <= 0:
            raise GatewayTimeout
        entry = self.config.models[model]
        try:
            client = self.factory(model, entry, self.config.routes[entry.route])
        except CALL_ERRORS:
            event("model_call", model=model, route=entry.route, ms=0, outcome=GatewayFailed.code)
            raise GatewayFailed from None
        if client.host not in self.allowed_hosts:
            raise GatewayRefused("host_refused")
        started = time.monotonic()
        outcome = "ok"
        with self.tracer.start_as_current_span("model_step", attributes={"model": model, "route": entry.route}) as span:
            try:
                return Reply(text=_run(client, text, limit), model=model, route=entry.route)
            except GatewayError as error:
                outcome = error.code
                raise
            finally:
                span.set_attribute("outcome", outcome)
                event("model_call", model=model, route=entry.route, ms=_ms(started), outcome=outcome)
