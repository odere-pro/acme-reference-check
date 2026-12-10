from __future__ import annotations

import json
import logging
from collections.abc import Callable
from dataclasses import dataclass
from functools import partial

from audit import AUDIT_RESULTS, AuditFieldError, AuditKey, AuditLine, AuditSink, AuditWriteFailed
from bundle import Referral
from kernel import INPUT_FAULTS, CheckState, Clock, Code, CodedError
from observe import event
from pipeline.contract import render
from pipeline.meters import METRICS_TABLE
from pipeline.trail import check_line, failure_line, write_audit
from pipeline.wiring import NO_MODEL, REFUSALS, Checked, Deps, breaker_event, check, is_ready, preflight, warm_up

__all__ = [
    "METRICS_TABLE",
    "Deps",
    "Outcome",
    "Prepare",
    "Trail",
    "breaker_event",
    "end_state",
    "failed",
    "is_ready",
    "preflight",
    "run",
    "warm_up",
]

Prepare = Callable[[], tuple[Referral, Deps]]


@dataclass(frozen=True)
class Trail:
    key: AuditKey
    user: str
    sink: AuditSink
    clock: Clock


@dataclass(frozen=True)
class Outcome:
    line: AuditLine
    result: Code | CheckState
    text: str = ""
    reason: Code | None = None

    def body(self) -> dict[str, str]:
        found = {"error_code": str(self.result)}
        return found if self.reason is None else {**found, "reason": str(self.reason)}


def end_state(checked: Checked) -> CheckState:
    if checked.failure in REFUSALS:
        return CheckState.REFUSED
    if checked.output.degraded:
        return CheckState.DEGRADED
    if checked.route == NO_MODEL:
        return CheckState.EMPTY_TEXT
    return CheckState.OK


def run(prepare: Prepare, trail: Trail, started: float) -> Outcome:
    return _audited(partial(_outcome, prepare, trail, started), trail, started)


def _audited(build: Callable[[], Outcome], trail: Trail, started: float) -> Outcome:
    outcome: Outcome | None = None
    try:
        outcome = build()
    finally:
        done = outcome or _fault(trail, started, None)
        try:
            write_audit(done.line, trail.sink)
        except AuditWriteFailed:
            done = Outcome(done.line, Code.AUDIT_WRITE_FAILED)
    return done


def _ms(trail: Trail, started: float) -> int:
    return int((trail.clock.monotonic() - started) * 1000)


def _fault(trail: Trail, started: float, error: CodedError | None) -> Outcome:
    if error is None:
        line = failure_line(Code.INTERNAL_ERROR, trail.key, trail.user, _ms(trail, started), trail.clock.now())
        return Outcome(line, Code.INTERNAL_ERROR)
    logged = Code.BAD_BUNDLE if error.code in INPUT_FAULTS - AUDIT_RESULTS else error.code
    line = failure_line(logged, trail.key, trail.user, _ms(trail, started), trail.clock.now())
    outcome = Outcome(line, error.code, reason=error.reason)
    return Outcome(line, error.code, json.dumps(outcome.body()), error.reason)


def _unknown(trail: Trail, started: float, error: Exception) -> Outcome:
    event("check_error", logging.ERROR, error_type=type(error).__name__)
    return _fault(trail, started, None)


def failed(trail: Trail, error: Exception) -> Outcome:
    started = trail.clock.monotonic()
    return _audited(partial(_unknown, trail, started, error), trail, started)


def _outcome(prepare: Prepare, trail: Trail, started: float) -> Outcome:
    try:
        referral, deps = prepare()
        checked = check(referral, deps)
        text = render(checked.output)
        line = check_line(checked, trail.key, trail.user, text, _ms(trail, started), trail.clock.now())
    except AuditFieldError as error:
        event("check_error", logging.ERROR, error_type=type(error).__name__, field=error.field)
        return Outcome(_fault(trail, started, None).line, Code.AUDIT_BAD_FIELD)
    except CodedError as error:
        if error.code in INPUT_FAULTS or error.code in AUDIT_RESULTS:
            return _fault(trail, started, error)
        return _unknown(trail, started, error)
    except Exception as error:
        return _unknown(trail, started, error)
    return Outcome(line, end_state(checked), text)
