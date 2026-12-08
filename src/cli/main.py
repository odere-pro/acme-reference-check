from __future__ import annotations

import argparse
import json
import os
from collections.abc import Callable, Sequence
from pathlib import Path

from bundle import BadBundle
from config import CHECKLIST_PATH, MODELS_PATH, ConfigError
from gateway import ClientFactory
from gateway.clients import real_factory
from pipeline.wiring import Deps, run_check
from rules import CHECKLIST_PATH

EXIT_OK = 0
EXIT_BAD_INPUT = 2


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="refgap", description="List what a draft referral misses.")
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("check", help="check one FHIR bundle")
    check.add_argument("bundle", type=Path)
    check.add_argument("--checklist", type=Path, default=CHECKLIST_PATH)
    check.add_argument("--models", type=Path, default=MODELS_PATH)
    return parser


def _error(out: Callable[[str], object], code: str) -> int:
    out(json.dumps({"error_code": code}))
    return EXIT_BAD_INPUT


def main(
    argv: Sequence[str] | None = None,
    factory: ClientFactory | None = None,
    out: Callable[[str], object] = print,
) -> int:
    args = _parser().parse_args(argv)
    deps = Deps(factory=factory or real_factory(os.environ), checklist=args.checklist, models=args.models)
    try:
        output = run_check(args.bundle, deps)
    except BadBundle as error:
        return _error(out, error.code)
    except ConfigError as error:
        return _error(out, error.code)
    out(output.model_dump_json(indent=2))
    return EXIT_OK
