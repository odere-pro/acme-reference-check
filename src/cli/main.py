from __future__ import annotations

import argparse
import os
import sys
from collections.abc import Callable, Mapping, Sequence
from functools import partial
from pathlib import Path

from audit import TOKEN_RE, AuditKeyMissing, audit_key, audit_sink
from bundle.adapter import load_bundle
from bundle.model import Referral
from cli.exits import EXIT_CODES
from config import (
    MODEL_ENV,
    MODELS_PATH,
    PROVIDER_ENV,
    DigestSource,
    ModelsConfig,
    RunConfig,
    Settings,
    load_models,
    resolve,
)
from config.files import load_prompt, load_rules
from gateway import TIME_LIMIT_S, ClientFactory
from gateway.clients import real_digests, real_factory
from kernel import SYSTEM_CLOCK, Clock, Code
from observe import ObserveError, setup_logging, setup_metrics, setup_tracing, stop_metrics
from pipeline.service import METRICS_TABLE, Deps, Trail, preflight, run
from rules import CHECKLIST_PATH, Rules

DEFAULT_USER = "cli-user"


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="refgap", description="List what a draft referral misses.")
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("check", help="check one FHIR bundle")
    check.add_argument("bundle", type=Path, help="the FHIR R4 bundle file of one draft referral")
    check.add_argument(
        "--checklist", type=Path, default=CHECKLIST_PATH, help="the checklist YAML of the receiving unit"
    )
    check.add_argument("--models", type=Path, default=MODELS_PATH, help="the models file with the routes and models")
    check.add_argument(
        "--audit",
        type=Path,
        default=None,
        help="one audit file for each line. Default: out/audit-<UTC day>.jsonl, one file each day",
    )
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


def _prepare(
    args: argparse.Namespace, make: Callable[[ModelsConfig, Rules, str, RunConfig], Deps], settings: Settings
) -> tuple[Referral, Deps]:
    config = load_models(args.models)
    run_config = resolve(config, settings, args.provider, args.model)
    deps = make(config, load_rules(args.checklist), load_prompt(), run_config)
    preflight(deps, settings.keys)
    return load_bundle(args.bundle), deps


def main(
    argv: Sequence[str] | None = None,
    factory: ClientFactory | None = None,
    out: Callable[[str], object] = print,
    time_limit_s: float = TIME_LIMIT_S,
    env: Mapping[str, str] | None = None,
    clock: Clock = SYSTEM_CLOCK,
    digests: DigestSource | None = None,
) -> int:
    args = _parser().parse_args(argv)
    if not TOKEN_RE.fullmatch(args.user):
        print(Code.BAD_REQUEST, file=sys.stderr)
        return EXIT_CODES[Code.BAD_REQUEST]
    settings = Settings.from_env(os.environ if env is None else env)
    try:
        key = audit_key(settings.audit_key, settings.audit_key_id)
        setup_logging(settings.log_level)
        provider = setup_tracing(settings.trace_mode, endpoint=settings.otlp_endpoint)
        setup_metrics(settings.metrics_mode, METRICS_TABLE, endpoint=settings.otlp_endpoint)
    except (AuditKeyMissing, ObserveError) as error:
        print(error.code, file=sys.stderr)
        return EXIT_CODES[Code(error.code)]
    started = clock.monotonic()
    trail = Trail(key, args.user, audit_sink(args.audit), clock)
    make = partial(
        Deps,
        factory or real_factory(settings.keys, provider),
        time_limit_s=time_limit_s,
        tracer_provider=provider,
        clock=clock,
        model_off=settings.model_off,
        digests=digests or real_digests(settings.keys),
    )
    try:
        outcome = run(partial(_prepare, args, make, settings), trail, started)
    finally:
        stop_metrics()
    if outcome.text:
        out(outcome.text)
    else:
        print(outcome.result, file=sys.stderr)
    return EXIT_CODES[outcome.result]
