from pathlib import Path

import pytest
import spec_lint

HEADER = "| ID | Requirement | Quote | Source | Verify |\n|---|---|---|---|---|\n"


def write(tmp_path: Path, rows: str, header: str = HEADER) -> Path:
    path = tmp_path / "req.md"
    path.write_text("# Title\n\nText.\n\n" + header + rows, encoding="utf-8")
    return path


def messages(path: Path) -> str:
    return "\n".join(spec_lint.lint_ids(path.read_text(encoding="utf-8")))


def test_good_file_has_no_error(tmp_path):
    path = write(
        tmp_path,
        '| B-M1 | Build a prototype. | "Build a small, working prototype" | Part 2, par. 1 | demo |\n'
        '| B-S1 | Use 15 to 30 cases. | "15–30 synthetic cases" | Part 2, par. 1 | eval |\n'
        '| R-M12 | Later stage row. | "a quote" | Part 3, par. 1 | test |\n',
    )
    assert spec_lint.lint_ids(path.read_text(encoding="utf-8")) == []
    assert spec_lint.main(["--ids", str(path)]) == 0


def test_duplicate_id(tmp_path):
    path = write(
        tmp_path,
        '| B-M1 | A. | "q" | Part 1, par. 1 | doc |\n| B-M1 | B. | "q" | Part 1, par. 1 | doc |\n',
    )
    assert "duplicate ID B-M1" in messages(path)
    assert spec_lint.main(["--ids", str(path)]) == 1


def test_duplicate_id_across_tables(tmp_path):
    path = write(
        tmp_path,
        '| B-M1 | A. | "q" | Part 1, par. 1 | doc |\n\nText.\n\n'
        + HEADER
        + '| B-M1 | B. | "q" | Part 1, par. 1 | doc |\n',
    )
    assert "duplicate ID B-M1" in messages(path)


@pytest.mark.parametrize("bad", ["B-M", "BM1", "B-X1", "b-m1", "B-M01", "B-M1a", "M1", ""])
def test_bad_id_form(tmp_path, bad):
    path = write(tmp_path, f'| {bad} | A. | "q" | Part 1, par. 1 | doc |\n')
    assert "bad ID form" in messages(path)
    assert spec_lint.main(["--ids", str(path)]) == 1


@pytest.mark.parametrize("quote", ["", '""', "“”", "   "])
def test_empty_quote(tmp_path, quote):
    path = write(tmp_path, f"| B-M1 | A. | {quote} | Part 1, par. 1 | doc |\n")
    assert "empty quote" in messages(path)


def test_empty_source(tmp_path):
    path = write(tmp_path, '| B-M1 | A. | "q" |  | doc |\n')
    assert "empty source" in messages(path)


@pytest.mark.parametrize("verify", ["", "manual", "Test", "test, demo", "tests"])
def test_bad_verify(tmp_path, verify):
    path = write(tmp_path, f'| B-M1 | A. | "q" | Part 1, par. 1 | {verify} |\n')
    assert "bad verify value" in messages(path)


@pytest.mark.parametrize("verify", ["test", "eval", "demo", "doc", "check", "`test`"])
def test_good_verify(tmp_path, verify):
    path = write(tmp_path, f'| B-M1 | A. | "q" | Part 1, par. 1 | {verify} |\n')
    assert messages(path) == ""


def test_quote_longer_than_12_words(tmp_path):
    quote = " ".join(["word"] * 13)
    path = write(tmp_path, f'| B-M1 | A. | "{quote}" | Part 1, par. 1 | doc |\n')
    assert "quote has 13 words" in messages(path)


def test_quote_of_12_words_is_good(tmp_path):
    quote = " ".join(["word"] * 12)
    path = write(tmp_path, f'| B-M1 | A. | "{quote}" | Part 1, par. 1 | doc |\n')
    assert messages(path) == ""


@pytest.mark.parametrize("column", ["quote", "source"])
def test_see_brief_is_not_a_value(tmp_path, column):
    cells = {"quote": '"q"', "source": "Part 1, par. 1"}
    cells[column] = "See brief"
    path = write(tmp_path, f"| B-M1 | A. | {cells['quote']} | {cells['source']} | doc |\n")
    assert "see brief" in messages(path)


def test_table_without_id_column_is_ignored(tmp_path):
    path = write(tmp_path, "| x | y |\n", header="| Idea | Fact |\n|---|---|\n")
    assert messages(path) == "line 0: no row with an ID in the file"


def test_id_table_without_quote_columns_checks_ids_only(tmp_path):
    path = write(tmp_path, "| B-M1 | a |\n| B-M1 | b |\n| nope | c |\n", header="| ID | Note |\n|---|---|\n")
    out = messages(path)
    assert "duplicate ID B-M1" in out
    assert "bad ID form" in out
    assert "quote" not in out


def test_escaped_pipe_stays_in_the_cell(tmp_path):
    path = write(tmp_path, '| B-M1 | A \\| B. | "q" | Part 1, par. 1 | doc |\n')
    assert messages(path) == ""


def test_file_with_no_id_row_fails(tmp_path):
    path = tmp_path / "req.md"
    path.write_text("# Title\n\nNo table.\n", encoding="utf-8")
    assert "no row with an ID" in messages(path)
    assert spec_lint.main(["--ids", str(path)]) == 1


def test_missing_file_exits_2(tmp_path):
    assert spec_lint.main(["--ids", str(tmp_path / "none.md")]) == 2


def test_error_line_has_the_line_number(tmp_path):
    path = write(tmp_path, '| B-M1 | A. | "q" | Part 1, par. 1 | nope |\n')
    assert messages(path).startswith("line 7:")
