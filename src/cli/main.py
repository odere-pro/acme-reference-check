from __future__ import annotations

import argparse
import json
import os
import sys
import time
from collections.abc import Callable, Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path

from audit import DEFAULT_PATH, AuditKeyMissing, AuditLine, audit_key, write_line
from bundle import BadBundle
from cli.trail import check_line, failure_line
from config import MODELS_PATH, ConfigError
from gateway import TIME_LIMIT_S, ClientFactory
from gateway.clients import real_factory
from pipeline import Deps, render, run_check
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
    check.add_argument("--models", type=Path, default=MODELS_PATH, help="the models file with the routes and roles")
    check.add_argument("--audit", type=Path, default=DEFAULT_PATH, help="the audit log, one JSON line per check")
    check.add_argument("--user", default=DEFAULT_USER, help="the user ID in the audit line")
    return parser


def _now() -> datetime:
    return datetime.now(UTC)


def _ms(started: float) -> int:
    return int((time.monotonic() - started) * 1000)


def main(
    argv: Sequence[str] | None = None,
    factory: ClientFactory | None = None,
    out: Callable[[str], object] = print,
    time_limit_s: float = TIME_LIMIT_S,
    env: Mapping[str, str] | None = None,
) -> int:
    args = _parser().parse_args(argv)
    environ = os.environ if env is None else env
    try:
        key = audit_key(environ)
    except AuditKeyMissing as error:
        print(error.code, file=sys.stderr)
        return error.exit_code
    started = time.monotonic()
    client_factory = factory or real_factory(environ)
    deps = Deps(client_factory, checklist=args.checklist, models=args.models, time_limit_s=time_limit_s)
    line: AuditLine | None = None
    try:
        checked = run_check(args.bundle, deps)
        text = render(checked.output)
        line = check_line(checked, key, args.user, text, _ms(started), _now())
    except (BadBundle, ConfigError) as error:
        line = failure_line(error.code, key, args.user, _ms(started), _now())
        out(json.dumps({"error_code": error.code}))
        return EXIT_BAD_INPUT
    finally:
        write_line(line or failure_line(INTERNAL_ERROR, key, args.user, _ms(started), _now()), args.audit)
    out(text)
    return EXIT_OK
