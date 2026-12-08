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


SLIDE_HEADING = re.compile(r"^## Slide (\d+)\b")
LINK = re.compile(r"^\[[^\]]*\]\(([^)#]+)[^)]*\)$")
SENTENCE_END = re.compile(r"[.?!][\"')\]]*(?:\s+|$)")
TIME_LINE = re.compile(r"^Time:\s*(\d+)\s*min\b")
SLIDES = 12
MAX_BULLETS = 3
MAX_SENTENCES = 4
TOTAL_MINUTES = 30
EXPECTED = "expected"


def _source_parts(cell: str) -> list[str]:
    parts = []
    for raw in cell.split(","):
        part = bare(raw.strip())
        link = LINK.match(raw.strip())
        parts.append(link.group(1) if link else part)
    return parts


def source_errors(cell: str, roots: tuple[Path, ...]) -> list[str]:
    if not bare(cell):
        return ["empty source"]
    errors = []
    for part in _source_parts(cell):
        if part.lower() == EXPECTED:
            continue
        if not part or not any((root / part).exists() for root in roots):
            errors.append(f"source '{part}' is not an existing path or '{EXPECTED}'")
    return errors


def _roots(base: Path) -> tuple[Path, ...]:
    return (Path.cwd(), base)


def lint_sources(text: str, base: Path) -> list[str]:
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
            column = names.index("source") if "source" in names else None
            previous = None
            continue
        previous = cells
        if column is None:
            continue
        rows += 1
        value = cells[column] if column < len(cells) else ""
        label = bare(cells[0]) or f"row {rows}"
        errors += [f"line {number}: {label}: {m}" for m in source_errors(value, _roots(base))]
    if rows == 0:
        errors.append("line 0: no row with a Source column in the file")
    return errors


def _sections(text: str) -> list[tuple[int, list[str]]]:
    sections: list[tuple[int, list[str]]] = []
    for line in text.splitlines():
        heading = SLIDE_HEADING.match(line)
        if heading:
            sections.append((int(heading.group(1)), []))
        elif line.startswith("## "):
            sections.append((0, []))
        elif sections:
            sections[-1][1].append(line)
    return [s for s in sections if s[0]]


def _value(lines: list[str], prefix: str) -> str | None:
    return next((line[len(prefix) :].strip() for line in lines if line.startswith(prefix)), None)


def _slide_errors(number: int, lines: list[str], roots: tuple[Path, ...]) -> tuple[list[str], int]:
    where = f"slide {number}"
    errors: list[str] = []
    source = _value(lines, "Source:")
    if source is None:
        errors.append(f"{where}: no Source line")
    else:
        errors += [f"{where}: {m}" for m in source_errors(source, roots)]
    bullets = sum(1 for line in lines if line.startswith(("- ", "* ")))
    if bullets > MAX_BULLETS:
        errors.append(f"{where}: {bullets} bullets, the limit is {MAX_BULLETS}")
    notes = _value(lines, "Notes:")
    if notes is None:
        errors.append(f"{where}: no Notes line")
    else:
        sentences = len(SENTENCE_END.findall(notes.strip()))
        if sentences > MAX_SENTENCES:
            errors.append(f"{where}: notes have {sentences} sentences, the limit is {MAX_SENTENCES}")
    time = next((TIME_LINE.match(line) for line in lines if TIME_LINE.match(line)), None)
    if time is None:
        errors.append(f"{where}: no Time line")
        return errors, 0
    return errors, int(time.group(1))


def lint_slides(text: str, base: Path) -> list[str]:
    sections = _sections(text)
    errors: list[str] = []
    if len(sections) != SLIDES:
        errors.append(f"{len(sections)} slides, need {SLIDES}")
    for index, (number, _lines) in enumerate(sections, 1):
        if number != index:
            errors.append(f"slide {number} is out of order: expected slide {index}")
    total = 0
    for number, lines in sections:
        slide_errors, minutes = _slide_errors(number, lines, _roots(base))
        errors += slide_errors
        total += minutes
    if total != TOTAL_MINUTES:
        errors.append(f"times add up to {total} min, need {TOTAL_MINUTES}")
    return errors


def slide_minutes(text: str) -> int:
    return sum(_slide_errors(n, lines, ())[1] for n, lines in _sections(text))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Lint a spec file.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--ids", metavar="FILE", help="check the ID tables of FILE")
    mode.add_argument("--decisions", metavar="FILE", help="check the Decision cells of FILE")
    mode.add_argument("--sources", metavar="FILE", help="check the Source cells of FILE")
    mode.add_argument("--slides", metavar="FILE", help="check the slide deck FILE")
    args = parser.parse_args(argv)
    path = Path(args.ids or args.decisions or args.sources or args.slides)
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as error:
        print(f"{path}: cannot read: {error.strerror}", file=sys.stderr)
        return 2
    if args.sources:
        errors = lint_sources(text, path.parent)
    elif args.slides:
        errors = lint_slides(text, path.parent)
    else:
        errors = lint_ids(text) if args.ids else lint_decisions(text)
    for message in errors:
        print(f"{path}: {message}")
    if errors:
        print(f"{path}: {len(errors)} error(s)")
        return 1
    if args.sources:
        print(f"{path}: Source cells good, 0 errors")
    elif args.slides:
        print(f"{path}: {SLIDES} slides, {slide_minutes(text)} min, 0 errors")
    elif args.ids:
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
