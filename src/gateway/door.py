"""The one model door. It refuses unmasked text and hosts off the allowlist, stops slow calls and walks a chain."""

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
CALL_ERRORS = (OSError, RuntimeError, ValueError)


class ModelClient(Protocol):
    host: str

    def complete(self, text: str) -> str: ...


ClientFactory = Callable[[str, ModelEntry, Route], ModelClient]
Accept = Callable[[str], bool]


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


class GatewayBadAnswer(GatewayError):
    code = "bad_schema"


STEP_FAULTS = (GatewayFailed, GatewayTimeout, GatewayBadAnswer)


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

    def _step(self, name: str, text: str, limit_s: float, accept: Accept | None) -> Reply:
        entry = self.config.models[name]
        try:
            client = self.factory(name, entry, self.config.routes[entry.route])
        except CALL_ERRORS:
            event("model_call", model=name, route=entry.route, ms=0, outcome=GatewayFailed.code)
            raise GatewayFailed from None
        if client.host not in self.allowed_hosts:
            raise GatewayRefused("host_refused")
        started = time.monotonic()
        outcome = "ok"
        with self.tracer.start_as_current_span("model_step", attributes={"model": name, "route": entry.route}) as span:
            try:
                answer = _run(client, text, limit_s)
                if accept is not None and not accept(answer):
                    raise GatewayBadAnswer
                return Reply(text=answer, model=name, route=entry.route)
            except GatewayError as error:
                outcome = error.code
                raise
            finally:
                span.set_attribute("outcome", outcome)
                event("model_call", model=name, route=entry.route, ms=_ms(started), outcome=outcome)

    def call(
        self,
        role: str,
        text: str,
        identity: Identity | None = None,
        chain: str | None = None,
        time_limit_s: float | None = None,
        accept: Accept | None = None,
    ) -> Reply:
        """The time limit covers the whole check. A chain step stops at its switch time, then the next step answers."""
        if find_pii(text, identity):
            raise PiiRefusedError
        limit = self.time_limit_s if time_limit_s is None else min(time_limit_s, self.time_limit_s)
        deadline = time.monotonic() + limit
        names = self.config.role_models(role, chain)
        switch = self.config.switch_times(role, chain)
        fault: GatewayError = GatewayFailed()
        for index, name in enumerate(names):
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise GatewayTimeout
            step_limit = min(switch[index], remaining) if index < len(switch) else remaining
            try:
                return self._step(name, text, step_limit, accept)
            except STEP_FAULTS as error:
                fault = error
                if index + 1 < len(names):
                    event("model_switch", from_model=name, to_model=names[index + 1], reason=error.code)
        raise fault
