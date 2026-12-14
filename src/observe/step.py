from __future__ import annotations

import time
from collections.abc import Callable

from opentelemetry.trace import Tracer

from observe.log import event

SPAN = "model_step"
EVENT = "model_call"
OK = "ok"


def model_step[T](
    tracer: Tracer,
    model: str,
    route: str,
    call: Callable[[], T],
    faults: tuple[type[Exception], ...],
    clock: Callable[[], float] = time.monotonic,
) -> T:
    started = clock()
    outcome = OK
    with tracer.start_as_current_span(SPAN, attributes={"model": model, "route": route}) as span:
        try:
            return call()
        except faults as error:
            outcome = str(getattr(error, "code", outcome))
            raise
        finally:
            span.set_attribute("outcome", outcome)
            event(EVENT, model=model, route=route, ms=int((clock() - started) * 1000), outcome=outcome)
