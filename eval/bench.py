from __future__ import annotations

import argparse
import base64
import json
import math
import os
import re
import secrets
import sys
import tempfile
from collections.abc import Mapping, Sequence
from dataclasses import asdict
from pathlib import Path

import yaml
from evaltask.stamp import code_hash, commit
from fastapi.testclient import TestClient

from api import create_app
from api.server import load_server
from config import MODELS_PATH, Settings, load_models, resolve
from gateway import ClientFactory
from kernel import SYSTEM_CLOCK, Clock

ROOT = Path(__file__).resolve().parents[1]
BUNDLES = sorted((ROOT / "data" / "synthetic").glob("bundle-*.json"))
TARGET_MS = 2000
FHIR = "application/fhir+json"
TIMING = re.compile(r"check;dur=(\d+)")
USER = "bench"
BENCH_RATE_PER_MINUTE = 600000
BENCH_BURST = 100000


def p95(values: Sequence[int]) -> int:
    return _rank(values, 0.95)


def _rank(values: Sequence[int], share: float) -> int:
    if not values:
        return 0
    ordered = sorted(values)
    return ordered[max(math.ceil(share * len(ordered)), 1) - 1]


def _env(env: Mapping[str, str]) -> dict[str, str]:
    local = {"REFGAP_AUTH_MODE": "basic", "REFGAP_API_USER": USER, "REFGAP_API_PASSWORD": secrets.token_hex(16)}
    return {"AUDIT_HMAC_KEY": secrets.token_hex(32), "AUDIT_HMAC_KEY_ID": "k-bench", **env, **local}


def _server(folder: Path) -> Path:
    path = folder / "server.yaml"
    limits = {**asdict(load_server()), "rate_per_minute": BENCH_RATE_PER_MINUTE, "burst": BENCH_BURST}
    path.write_text(yaml.safe_dump(limits), encoding="utf-8")
    return path


def _client(factory: ClientFactory | None, env: dict[str, str], clock: Clock, audit: Path) -> TestClient:
    app = create_app(factory, env=env, audit=audit, clock=clock, server=_server(audit.parent))
    token = base64.b64encode(f"{env['REFGAP_API_USER']}:{env['REFGAP_API_PASSWORD']}".encode()).decode()
    return TestClient(app, raise_server_exceptions=False, headers={"authorization": f"Basic {token}"})


def _check(api: TestClient, bundle: Path) -> tuple[int | None, bool]:
    response = api.post("/v1/check", content=bundle.read_bytes(), headers={"content-type": FHIR})
    found = TIMING.search(response.headers.get("server-timing", ""))
    if response.status_code != 200 or found is None:
        return None, False
    return int(found.group(1)), response.json().get("degraded") is True


def _row(results: list[tuple[int | None, bool]], model: str, clock: Clock) -> dict[str, object]:
    durations = [ms for ms, _ in results if ms is not None]
    value = p95(durations)
    errors = len(results) - len(durations)
    degraded = sum(flag for _, flag in results)
    return {
        "date": clock.now().isoformat(),
        "commit": commit(),
        "code_hash": code_hash(ROOT),
        "model": model,
        "runs": len(results),
        "errors": errors,
        "degraded": degraded,
        "p50_ms": _rank(durations, 0.5),
        "p95_ms": value,
        "max_ms": max(durations, default=0),
        "target_ms": TARGET_MS,
        "pass": bool(durations) and errors == 0 and degraded == 0 and value <= TARGET_MS,
    }


def run_bench(
    factory: ClientFactory | None, env: Mapping[str, str], clock: Clock, runs: int, out: Path, warm: int = 1
) -> dict[str, object]:
    model = resolve(load_models(MODELS_PATH), Settings.from_env(env)).model
    with tempfile.TemporaryDirectory(prefix="bench-audit-") as audit_dir:
        full = _env(env)
        with _client(factory, full, clock, Path(audit_dir) / "audit.jsonl") as api:
            for n in range(warm):
                _check(api, BUNDLES[n % len(BUNDLES)])
            results = [_check(api, BUNDLES[n % len(BUNDLES)]) for n in range(runs)]
    row = _row(results, model, clock)
    out.mkdir(parents=True, exist_ok=True)
    with (out / "bench.jsonl").open("a", encoding="utf-8") as sink:
        sink.write(json.dumps(row) + "\n")
    return row


def exit_code(row: Mapping[str, object]) -> int:
    return 0 if row["pass"] is True else 1


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="p95 of the whole check through the local API")
    parser.add_argument("--runs", type=int, default=20)
    parser.add_argument("--out", type=Path, default=ROOT / "eval")
    args = parser.parse_args(argv)
    env = dict(os.environ)
    row = run_bench(None, env, SYSTEM_CLOCK, args.runs, args.out)
    print(" ".join(f"{key}={value}" for key, value in row.items()))
    return exit_code(row)


if __name__ == "__main__":
    sys.exit(main())
