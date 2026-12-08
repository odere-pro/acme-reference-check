from __future__ import annotations

import argparse
import json
import os
import sys
import time
from collections.abc import Callable, Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path

from audit import DEFAULT_PATH, AuditKeyMissing, audit_key, write_line
from bundle import BadBundle
from cli.trail import check_line, failure_line
from config import MODELS_PATH, ConfigError
from gateway import TIME_LIMIT_S, ClientFactory
from gateway.clients import real_factory
from pipeline.wiring import Deps, run_check
from rules import CHECKLIST_PATH

EXIT_OK = 0
EXIT_BAD_INPUT = 2
DEFAULT_USER = "cli-user"


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="refgap", description="List what a draft referral misses.")
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("check", help="check one FHIR bundle")
    check.add_argument("bundle", type=Path)
    check.add_argument("--checklist", type=Path, default=CHECKLIST_PATH)
    check.add_argument("--models", type=Path, default=MODELS_PATH)
    check.add_argument("--audit", type=Path, default=DEFAULT_PATH)
    check.add_argument("--user", default=DEFAULT_USER)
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
    try:
        checked = run_check(args.bundle, deps)
    except (BadBundle, ConfigError) as error:
        write_line(failure_line(error.code, key, args.user, _ms(started), _now()), args.audit)
        out(json.dumps({"error_code": error.code}))
        return EXIT_BAD_INPUT
    text = checked.output.model_dump_json(indent=2)
    write_line(check_line(checked, key, args.user, text, _ms(started), _now()), args.audit)
    out(text)
    return EXIT_OK
