from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

MTOK = 1_000_000
MODEL_TASK = "model"


@dataclass(frozen=True)
class Price:
    input_usd_per_mtok: float
    output_usd_per_mtok: float
    source: str


@dataclass(frozen=True)
class Row:
    model: str
    calls: int
    input_tokens: int
    output_tokens: int
    total_usd: float | None
    usd_per_call: float | None
    price_source: str
    tokens_measured: bool


def read_calls(path: Path) -> list[dict[str, Any]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def read_prices(path: Path) -> dict[str, Price]:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    prices: dict[str, Price] = {}
    for name, entry in (data.get("models") or {}).items():
        price = (entry or {}).get("price")
        if price:
            prices[name] = Price(
                float(price["input_usd_per_mtok"]), float(price["output_usd_per_mtok"]), str(price.get("source", ""))
            )
    return prices


def _row(model: str, calls: list[dict[str, Any]], price: Price | None) -> Row:
    tin = sum(int(c.get("input_tokens", 0)) for c in calls)
    tout = sum(int(c.get("output_tokens", 0)) for c in calls)
    total = None if price is None else (tin * price.input_usd_per_mtok + tout * price.output_usd_per_mtok) / MTOK
    per_call = None if total is None else total / len(calls)
    source = "no price" if price is None else price.source
    return Row(model, len(calls), tin, tout, total, per_call, source, tin + tout > 0)


def summarise(calls: list[dict[str, Any]], prices: dict[str, Price]) -> dict[str, Row]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for item in calls:
        if item.get("task", MODEL_TASK) == MODEL_TASK:
            grouped.setdefault(str(item["model"]), []).append(item)
    return {model: _row(model, items, prices.get(model)) for model, items in grouped.items()}


def _usd(value: float | None) -> str:
    return "none" if value is None else f"{value:.6f}"


def line(row: Row) -> str:
    tokens = "measured" if row.tokens_measured else "not_measured"
    return (
        f"{row.model}: calls={row.calls} input_tokens={row.input_tokens} output_tokens={row.output_tokens} "
        f"tokens={tokens} total_usd={_usd(row.total_usd)} usd_per_call={_usd(row.usd_per_call)} "
        f"price_source={row.price_source!r}"
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Cost per model call.")
    parser.add_argument("--calls", type=Path, default=Path("eval/calls.jsonl"))
    parser.add_argument("--models", type=Path, default=Path("models.yaml"))
    args = parser.parse_args(argv)
    try:
        rows = summarise(read_calls(args.calls), read_prices(args.models))
    except OSError as error:
        print(f"cost: cannot read: {error.strerror}", file=sys.stderr)
        return 2
    for row in rows.values():
        print(line(row))
    return 0


if __name__ == "__main__":
    sys.exit(main())
