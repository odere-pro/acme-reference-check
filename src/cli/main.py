from __future__ import annotations

import argparse
import json
import os
import sys
from collections.abc import Callable, Mapping, Sequence
from functools import partial
from pathlib import Path

from audit import DEFAULT_PATH, AuditKeyMissing, AuditLine, AuditWriteFailed, FileAuditSink, audit_key
from bundle import BadBundle
from cli.exits import EXIT_CODES
from cli.trail import check_line, failure_line, record
from config import (
    MODEL_ENV,
    MODELS_PATH,
    PROVIDER_ENV,
    ConfigError,
    ModelsConfig,
    RunConfig,
    Settings,
    load_models,
    resolve,
)
from config.files import load_prompt, load_rules
from gateway import TIME_LIMIT_S, ClientFactory
from gateway.clients import real_factory
from kernel import SYSTEM_CLOCK, Clock, Code
from observe import BadLogLevel, BadTraceMode, setup_logging, setup_tracing
from pipeline import Deps, preflight, render, run_check
from rules import CHECKLIST_PATH, Rules

DEFAULT_USER = "cli-user"
INTERNAL_ERROR = Code.INTERNAL_ERROR


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="refgap", description="List what a draft referral misses.")
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("check", help="check one FHIR bundle")
    check.add_argument("bundle", type=Path, help="the FHIR R4 bundle file of one draft referral")
    check.add_argument(
        "--checklist", type=Path, default=CHECKLIST_PATH, help="the checklist YAML of the receiving unit"
    )
    check.add_argument("--models", type=Path, default=MODELS_PATH, help="the models file with the routes and models")
    check.add_argument("--audit", type=Path, default=DEFAULT_PATH, help="the audit log, one JSON line per check")
    check.add_argument("--user", default=DEFAULT_USER, help="the user ID in the audit line")
    check.add_argument(
        "--provider",
        default=None,
        help=f"the route of the models file: local or openrouter. Default: {PROVIDER_ENV}, else local",
    )
    check.add_argument(
        "--model",
        default=None,
        help=f"a model of the models file. Default: {MODEL_ENV}, else the route default. "
        "openrouter needs this option and ROUTER_API_KEY",
    )
    return parser


def _ms(clock: Clock, started: float) -> int:
    return int((clock.monotonic() - started) * 1000)


def _outcome(
    args: argparse.Namespace,
    make: Callable[[ModelsConfig, Rules, str, RunConfig], Deps],
    settings: Settings,
    key: bytes,
    started: float,
    clock: Clock,
) -> tuple[AuditLine, str, int]:
    try:
        config = load_models(args.models)
        run = resolve(config, settings, args.provider, args.model)
        deps = make(config, load_rules(args.checklist), load_prompt(), run)
        preflight(deps, settings.keys)
        checked = run_check(args.bundle, deps)
    except (BadBundle, ConfigError) as error:
        line = failure_line(error.code, key, args.user, _ms(clock, started), clock.now())
        return line, json.dumps({"error_code": error.code}), EXIT_CODES[error.code]
    text = render(checked.output)
    return check_line(checked, key, args.user, text, _ms(clock, started), clock.now()), text, EXIT_CODES[Code.OK]


def main(
    argv: Sequence[str] | None = None,
    factory: ClientFactory | None = None,
    out: Callable[[str], object] = print,
    time_limit_s: float = TIME_LIMIT_S,
    env: Mapping[str, str] | None = None,
    clock: Clock = SYSTEM_CLOCK,
) -> int:
    """The output goes to stdout only after its audit line is written. A failed audit write gives exit 4."""
    args = _parser().parse_args(argv)
    settings = Settings.from_env(os.environ if env is None else env)
    try:
        key = audit_key(settings.audit_key)
        setup_logging(settings.log_level)
        provider = setup_tracing(settings.trace_mode)
    except (AuditKeyMissing, BadLogLevel, BadTraceMode) as error:
        print(error.code, file=sys.stderr)
        return EXIT_CODES[error.code]
    started = clock.monotonic()
    sink = FileAuditSink(args.audit)
    make = partial(
        Deps,
        factory or real_factory(settings.keys, provider),
        time_limit_s=time_limit_s,
        tracer_provider=provider,
        clock=clock,
    )
    try:
        line, text, code = _outcome(args, make, settings, key, started, clock)
    except Exception:
        record(failure_line(INTERNAL_ERROR, key, args.user, _ms(clock, started), clock.now()), sink)
        raise
    try:
        record(line, sink)
    except AuditWriteFailed as error:
        print(error.code, file=sys.stderr)
        return EXIT_CODES[error.code]
    out(text)
    return code
