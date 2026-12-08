from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ID_FORM = re.compile(r"^[BR]-[MS][1-9][0-9]*$")
VERIFY_VALUES = ("test", "eval", "demo", "doc", "check")
MAX_QUOTE_WORDS = 12
QUOTE_MARKS = "\"'\u201c\u201d\u201e\u2018\u2019`*_ "
SEPARATOR = re.compile(r"^:?-{3,}:?$")
PIPE = "\x00"


def split_row(line: str) -> list[str] | None:
    text = line.strip()
    if not text.startswith("|"):
        return None
    text = text.replace("\\|", PIPE).strip("|")
    return [cell.strip().replace(PIPE, "|") for cell in text.split("|")]


def is_separator(cells: list[str]) -> bool:
    return bool(cells) and all(SEPARATOR.match(cell) for cell in cells)


def bare(cell: str) -> str:
    return cell.strip(QUOTE_MARKS)


def _cell(cells: list[str], columns: dict[str, int], name: str) -> str | None:
    index = columns.get(name)
    if index is None:
        return None
    return cells[index] if index < len(cells) else ""


def _id_errors(number: int, row_id: str, seen: dict[str, int]) -> list[str]:
    if not ID_FORM.match(row_id):
        return [f"line {number}: bad ID form '{row_id}'"]
    if row_id in seen:
        return [f"line {number}: duplicate ID {row_id} (first on line {seen[row_id]})"]
    seen[row_id] = number
    return []


def _quote_errors(where: str, quote: str | None) -> list[str]:
    if quote is None:
        return []
    words = len(bare(quote).split())
    if words == 0:
        return [f"{where}: empty quote"]
    if words > MAX_QUOTE_WORDS:
        return [f"{where}: quote has {words} words, the limit is {MAX_QUOTE_WORDS}"]
    return []


def _value_errors(where: str, quote: str | None, source: str | None, verify: str | None) -> list[str]:
    errors: list[str] = []
    if source is not None and not bare(source):
        errors.append(f"{where}: empty source")
    for name, value in (("quote", quote), ("source", source)):
        if value is not None and bare(value).lower().rstrip(".") == "see brief":
            errors.append(f"{where}: {name} says 'see brief'")
    if verify is not None and bare(verify) not in VERIFY_VALUES:
        errors.append(f"{where}: bad verify value '{bare(verify)}', use one of: {', '.join(VERIFY_VALUES)}")
    return errors


def _row_errors(number: int, cells: list[str], columns: dict[str, int], seen: dict[str, int]) -> list[str]:
    row_id = bare(_cell(cells, columns, "id") or "")
    where = f"line {number}: {row_id}"
    quote = _cell(cells, columns, "quote")
    errors = _id_errors(number, row_id, seen) + _quote_errors(where, quote)
    return errors + _value_errors(where, quote, _cell(cells, columns, "source"), _cell(cells, columns, "verify"))


def lint_ids(text: str) -> list[str]:
    errors: list[str] = []
    seen: dict[str, int] = {}
    columns: dict[str, int] | None = None
    previous: list[str] | None = None
    rows = 0

    for number, line in enumerate(text.splitlines(), 1):
        cells = split_row(line)
        if cells is None:
            columns, previous = None, None
            continue
        if is_separator(cells):
            names = [cell.lower() for cell in previous or []]
            columns = {name: i for i, name in enumerate(names)} if "id" in names else None
            previous = None
            continue
        previous = cells
        if columns is None:
            continue
        rows += 1
        errors += _row_errors(number, cells, columns, seen)

    if rows == 0:
        errors.append("line 0: no row with an ID in the file")
    return errors


def lint_decisions(text: str) -> list[str]:
    errors: list[str] = []
    column: int | None = None
    previous: list[str] | None = None
    rows = 0

    for number, line in enumerate(text.splitlines(), 1):
        cells = split_row(line)
        if cells is None:
            column, previous = None, None
            continue
        if is_separator(cells):
            names = [cell.lower() for cell in previous or []]
            column = names.index("decision") if "decision" in names else None
            previous = None
            continue
        previous = cells
        if column is None:
            continue
        rows += 1
        value = cells[column] if column < len(cells) else ""
        if not bare(value):
            label = bare(cells[0]) or f"row {rows}"
            errors.append(f"line {number}: {label}: empty decision")

    if rows == 0:
        errors.append("line 0: no row with a Decision column in the file")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Lint a spec file.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--ids", metavar="FILE", help="check the ID tables of FILE")
    mode.add_argument("--decisions", metavar="FILE", help="check the Decision cells of FILE")
    args = parser.parse_args(argv)
    path = Path(args.ids or args.decisions)
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as error:
        print(f"{path}: cannot read: {error.strerror}", file=sys.stderr)
        return 2
    errors = lint_ids(text) if args.ids else lint_decisions(text)
    for message in errors:
        print(f"{path}: {message}")
    if errors:
        print(f"{path}: {len(errors)} error(s)")
        return 1
    if args.ids:
        print(f"{path}: {len(seen_ids(text))} IDs, 0 errors")
    else:
        print(f"{path}: {count_decisions(text)} decisions, 0 errors")
    return 0


def count_decisions(text: str) -> int:
    rows = 0
    column = False
    previous: list[str] | None = None
    for line in text.splitlines():
        cells = split_row(line)
        if cells is None:
            column, previous = False, None
        elif is_separator(cells):
            column = "decision" in [cell.lower() for cell in previous or []]
            previous = None
        else:
            previous = cells
            rows += column
    return rows


def seen_ids(text: str) -> list[str]:
    ids: list[str] = []
    columns: int | None = None
    previous: list[str] | None = None
    for line in text.splitlines():
        cells = split_row(line)
        if cells is None:
            columns, previous = None, None
        elif is_separator(cells):
            names = [cell.lower() for cell in previous or []]
            columns = names.index("id") if "id" in names else None
            previous = None
        else:
            previous = cells
            if columns is not None and columns < len(cells):
                ids.append(bare(cells[columns]))
    return ids


if __name__ == "__main__":
    sys.exit(main())
