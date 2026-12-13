from __future__ import annotations

import argparse
import json
import os
import sys
import time
from collections.abc import Callable, Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path

from audit import DEFAULT_PATH, AuditKeyMissing, AuditLine, AuditWriteFailed, audit_key
from bundle import BadBundle
from cli.trail import check_line, failure_line, record
from config import MODELS_PATH, ConfigError
from gateway import TIME_LIMIT_S, ClientFactory
from gateway.clients import real_factory
from observe import BadLogLevel, BadTraceMode, setup_logging, setup_tracing
from pipeline import MODEL_ENV, PROVIDER_ENV, Deps, preflight, render, run_check, selection_from
from rules import CHECKLIST_PATH

EXIT_OK = 0
EXIT_BAD_INPUT = 2
DEFAULT_USER = "cli-user"
INTERNAL_ERROR = "error"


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


def _now() -> datetime:
    return datetime.now(UTC)


def _ms(started: float) -> int:
    return int((time.monotonic() - started) * 1000)


def _outcome(
    args: argparse.Namespace, deps: Deps, env: Mapping[str, str], key: bytes, started: float
) -> tuple[AuditLine, str, int]:
    try:
        preflight(deps, env)
        checked = run_check(args.bundle, deps)
    except (BadBundle, ConfigError) as error:
        line = failure_line(error.code, key, args.user, _ms(started), _now())
        return line, json.dumps({"error_code": error.code}), EXIT_BAD_INPUT
    text = render(checked.output)
    return check_line(checked, key, args.user, text, _ms(started), _now()), text, EXIT_OK


def main(
    argv: Sequence[str] | None = None,
    factory: ClientFactory | None = None,
    out: Callable[[str], object] = print,
    time_limit_s: float = TIME_LIMIT_S,
    env: Mapping[str, str] | None = None,
) -> int:
    """The output goes to stdout only after its audit line is written. A failed audit write gives exit 4."""
    args = _parser().parse_args(argv)
    environ = os.environ if env is None else env
    try:
        key = audit_key(environ)
        setup_logging(environ)
        provider = setup_tracing(environ)
    except (AuditKeyMissing, BadLogLevel, BadTraceMode) as error:
        print(error.code, file=sys.stderr)
        return error.exit_code
    started = time.monotonic()
    env_provider, env_model = selection_from(environ)
    deps = Deps(
        factory or real_factory(environ, provider),
        checklist=args.checklist,
        models=args.models,
        time_limit_s=time_limit_s,
        provider=args.provider or env_provider,
        model=args.model or env_model,
        tracer_provider=provider,
    )
    try:
        line, text, code = _outcome(args, deps, environ, key, started)
    except Exception:
        record(failure_line(INTERNAL_ERROR, key, args.user, _ms(started), _now()), args.audit)
        raise
    try:
        record(line, args.audit)
    except AuditWriteFailed as error:
        print(error.code, file=sys.stderr)
        return error.exit_code
    out(text)
    return code
