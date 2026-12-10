from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass

from opentelemetry import trace

from config.schema import ModelEntry, ModelsConfig, Route
from gateway.ports import ClientFactory, Completion, ModelClient
from kernel import Code, CodedError
from observe import model_step
from privacy import Identity, MaskedText, find_pii
from resilience import Busy, CallFailed, Slots, TimedOut, call_with_limit
from secure import allowed_host

TIME_LIMIT_S = 10.0
CALL_ERRORS = (OSError, RuntimeError, ValueError)


class GatewayError(CodedError):
    pass


class GatewayRefused(GatewayError):
    pass


class PiiRefusedError(GatewayRefused):
    def __init__(self) -> None:
        super().__init__(Code.PII_REFUSED)


class GatewayFailed(GatewayError):
    code = Code.MODEL_ERROR


class GatewayTimeout(GatewayError):
    code = Code.TIME_OUT


class GatewayBusy(GatewayError):
    code = Code.MODEL_BUSY


@dataclass(frozen=True)
class Reply:
    text: str
    model: str
    route: str
    in_tokens: int = 0
    out_tokens: int = 0


def _run(client: ModelClient, text: str, wait_s: float, slots: Slots | None) -> Completion:
    def attempt() -> str | Completion | GatewayFailed:
        try:
            return client.complete(text, wait_s)
        except GatewayFailed as fault:
            return fault

    try:
        answer = call_with_limit(attempt, wait_s, CALL_ERRORS, slots)
    except Busy:
        raise GatewayBusy from None
    except TimedOut:
        raise GatewayTimeout from None
    except CallFailed:
        raise GatewayFailed from None
    if isinstance(answer, GatewayFailed):
        raise GatewayFailed(answer.code) from None
    return answer if isinstance(answer, Completion) else Completion(answer)


def _client(factory: ClientFactory, model: str, entry: ModelEntry, route: Route) -> ModelClient:
    try:
        return factory(model, entry, route)
    except GatewayFailed as fault:
        raise GatewayFailed(fault.code) from None
    except CALL_ERRORS:
        raise GatewayFailed from None


class Gateway:
    def __init__(
        self,
        config: ModelsConfig,
        factory: ClientFactory,
        time_limit_s: float = TIME_LIMIT_S,
        tracer_provider: trace.TracerProvider | None = None,
        slots: Slots | None = None,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.config = config
        self.slots = slots
        self.factory = factory
        self.time_limit_s = time_limit_s
        self.clock = clock
        self.allowed_hosts = config.allowed_hosts()
        self.tracer = trace.get_tracer("refgap.gateway", tracer_provider=tracer_provider)

    def call(
        self, model: str, text: MaskedText, identity: Identity | None = None, time_limit_s: float | None = None
    ) -> Reply:
        entry = self.config.models[model]

        def step() -> Reply:
            return self._call(model, entry, text, identity, time_limit_s)

        return model_step(
            self.tracer,
            model,
            entry.route,
            step,
            (GatewayError,),
            self.clock,
            counts=lambda reply: (reply.in_tokens, reply.out_tokens),
        )

    def _call(
        self, model: str, entry: ModelEntry, text: MaskedText, identity: Identity | None, time_limit_s: float | None
    ) -> Reply:
        if find_pii(text, identity):
            raise PiiRefusedError
        limit = self.time_limit_s if time_limit_s is None else min(time_limit_s, self.time_limit_s)
        if limit <= 0:
            raise GatewayTimeout
        route = self.config.routes[entry.route]
        client = _client(self.factory, model, entry, route)
        if client.host != route.host or not allowed_host(client.host, self.allowed_hosts):
            raise GatewayRefused(Code.HOST_REFUSED)
        answer = _run(client, text, limit, self.slots)
        return Reply(answer.text, model, entry.route, answer.in_tokens, answer.out_tokens)
