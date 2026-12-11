from __future__ import annotations

import argparse
import asyncio
import os
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path

from devkit_evals.cases import Case, load_cases
from devkit_evals.selection import Selection
from evaltask import task
from evaltask.scorer import DEGRADED_MISS, score

from config import MODELS_PATH, Settings, load_models, resolve

ROOT = Path(__file__).resolve().parents[1]
SPLIT = "test"
SIZE = 5
OK = "ok"
LABEL_MISS = "label_miss"
DEGRADED = "degraded"
ERROR = "error"


def golden() -> list[Case]:
    cases = [c for c in load_cases(ROOT / "eval").cases if c.split == SPLIT]
    if len(cases) != SIZE:
        raise ValueError("probe_size")
    return cases


def probe_case(case: Case, model: str) -> str:
    try:
        traced = asyncio.run(task.run_check(case, Selection(None, (model,))))
    except (OSError, RuntimeError, ValueError):
        return ERROR
    result = score(case, traced.output)
    if result.passed:
        return OK
    return DEGRADED if DEGRADED_MISS in result.misses else LABEL_MISS


def main(argv: Sequence[str] | None = None, env: Mapping[str, str] | None = None) -> int:
    argparse.ArgumentParser(description="The daily probe: 5 golden cases through the gateway").parse_args(argv)
    settings = Settings.from_env(os.environ if env is None else env)
    model = resolve(load_models(MODELS_PATH), settings).model
    codes = {case.id: probe_case(case, model) for case in golden()}
    failed = {case_id: code for case_id, code in codes.items() if code != OK}
    for case_id, code in failed.items():
        print(f"probe {case_id} {code}")
    print(f"probe pass={len(codes) - len(failed)} fail={len(failed)} model={model}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
