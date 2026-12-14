from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol

from opentelemetry import trace

from config.schema import ModelEntry, ModelsConfig, Route
from kernel import Code, CodedError
from observe import event, model_step
from privacy import Identity, MaskedText, find_pii
from resilience import Busy, CallFailed, Slots, TimedOut, call_with_limit
from secure import allowed_host

TIME_LIMIT_S = 10.0
CALL_ERRORS = (OSError, RuntimeError, ValueError)


@dataclass(frozen=True)
class Completion:
    text: str
    in_tokens: int = 0
    out_tokens: int = 0


class ModelClient(Protocol):
    host: str

    def complete(self, text: str, timeout_s: float) -> str | Completion: ...


ClientFactory = Callable[[str, ModelEntry, Route], ModelClient]


class GatewayError(CodedError):
    code = Code.GATEWAY_ERROR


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


def _reply(answer: Completion, model: str, route: str) -> Reply:
    return Reply(answer.text, model, route, answer.in_tokens, answer.out_tokens)


class Gateway:
    def __init__(
        self,
        config: ModelsConfig,
        factory: ClientFactory,
        time_limit_s: float = TIME_LIMIT_S,
        tracer_provider: trace.TracerProvider | None = None,
        slots: Slots | None = None,
    ) -> None:
        self.config = config
        self.slots = slots
        self.factory = factory
        self.time_limit_s = time_limit_s
        self.allowed_hosts = config.allowed_hosts()
        self.tracer = trace.get_tracer("refgap.gateway", tracer_provider=tracer_provider)

    def call(
        self, model: str, text: MaskedText, identity: Identity | None = None, time_limit_s: float | None = None
    ) -> Reply:
        if find_pii(text, identity):
            raise PiiRefusedError
        limit = self.time_limit_s if time_limit_s is None else min(time_limit_s, self.time_limit_s)
        if limit <= 0:
            raise GatewayTimeout
        entry = self.config.models[model]
        try:
            client = self.factory(model, entry, self.config.routes[entry.route])
        except GatewayFailed as fault:
            event("model_call", model=model, route=entry.route, ms=0, outcome=fault.code)
            raise GatewayFailed(fault.code) from None
        except CALL_ERRORS:
            event("model_call", model=model, route=entry.route, ms=0, outcome=GatewayFailed.code)
            raise GatewayFailed from None
        if not allowed_host(client.host, self.allowed_hosts):
            raise GatewayRefused(Code.HOST_REFUSED)
        return model_step(
            self.tracer,
            model,
            entry.route,
            lambda: _reply(_run(client, text, limit, self.slots), model, entry.route),
            (GatewayError,),
            counts=lambda reply: (reply.in_tokens, reply.out_tokens),
        )
