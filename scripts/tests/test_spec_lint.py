from pathlib import Path

import pytest
import spec_lint

pytestmark = pytest.mark.req("B-M34")

HEADER = "| ID | Requirement | Quote | Source | Verify |\n|---|---|---|---|---|\n"


def write(tmp_path: Path, rows: str, header: str = HEADER) -> Path:
    path = tmp_path / "req.md"
    path.write_text("# Title\n\nText.\n\n" + header + rows, encoding="utf-8")
    return path


def messages(path: Path) -> str:
    return "\n".join(spec_lint.lint_ids(path.read_text(encoding="utf-8")))


def test_good_file_has_no_error(tmp_path: Path) -> None:
    path = write(
        tmp_path,
        '| B-M1 | Build a prototype. | "Build a small, working prototype" | Part 2, par. 1 | demo |\n'
        '| B-S1 | Use 15 to 30 cases. | "15\u201330 synthetic cases" | Part 2, par. 1 | eval |\n'
        '| R-M12 | Later stage row. | "a quote" | Part 3, par. 1 | test |\n',
    )
    assert spec_lint.lint_ids(path.read_text(encoding="utf-8")) == []
    assert spec_lint.main(["--ids", str(path)]) == 0


def test_duplicate_id(tmp_path: Path) -> None:
    path = write(
        tmp_path,
        '| B-M1 | A. | "q" | Part 1, par. 1 | doc |\n| B-M1 | B. | "q" | Part 1, par. 1 | doc |\n',
    )
    assert "duplicate ID B-M1" in messages(path)
    assert spec_lint.main(["--ids", str(path)]) == 1


def test_duplicate_id_across_tables(tmp_path: Path) -> None:
    path = write(
        tmp_path,
        '| B-M1 | A. | "q" | Part 1, par. 1 | doc |\n\nText.\n\n'
        + HEADER
        + '| B-M1 | B. | "q" | Part 1, par. 1 | doc |\n',
    )
    assert "duplicate ID B-M1" in messages(path)


@pytest.mark.parametrize("bad", ["B-M", "BM1", "B-X1", "b-m1", "B-M01", "B-M1a", "M1", ""])
def test_bad_id_form(tmp_path: Path, bad: str) -> None:
    path = write(tmp_path, f'| {bad} | A. | "q" | Part 1, par. 1 | doc |\n')
    assert "bad ID form" in messages(path)
    assert spec_lint.main(["--ids", str(path)]) == 1


@pytest.mark.parametrize("quote", ["", '""', "\u201c\u201d", "   "])
def test_empty_quote(tmp_path: Path, quote: str) -> None:
    path = write(tmp_path, f"| B-M1 | A. | {quote} | Part 1, par. 1 | doc |\n")
    assert "empty quote" in messages(path)


def test_empty_source(tmp_path: Path) -> None:
    path = write(tmp_path, '| B-M1 | A. | "q" |  | doc |\n')
    assert "empty source" in messages(path)


@pytest.mark.parametrize("verify", ["", "manual", "Test", "test, demo", "tests"])
def test_bad_verify(tmp_path: Path, verify: str) -> None:
    path = write(tmp_path, f'| B-M1 | A. | "q" | Part 1, par. 1 | {verify} |\n')
    assert "bad verify value" in messages(path)


@pytest.mark.parametrize("verify", ["test", "eval", "demo", "doc", "check", "`test`"])
def test_good_verify(tmp_path: Path, verify: str) -> None:
    path = write(tmp_path, f'| B-M1 | A. | "q" | Part 1, par. 1 | {verify} |\n')
    assert messages(path) == ""


def test_quote_longer_than_12_words(tmp_path: Path) -> None:
    quote = " ".join(["word"] * 13)
    path = write(tmp_path, f'| B-M1 | A. | "{quote}" | Part 1, par. 1 | doc |\n')
    assert "quote has 13 words" in messages(path)


def test_quote_of_12_words_is_good(tmp_path: Path) -> None:
    quote = " ".join(["word"] * 12)
    path = write(tmp_path, f'| B-M1 | A. | "{quote}" | Part 1, par. 1 | doc |\n')
    assert messages(path) == ""


@pytest.mark.parametrize("column", ["quote", "source"])
def test_see_brief_is_not_a_value(tmp_path: Path, column: str) -> None:
    cells = {"quote": '"q"', "source": "Part 1, par. 1"}
    cells[column] = "See brief"
    path = write(tmp_path, f"| B-M1 | A. | {cells['quote']} | {cells['source']} | doc |\n")
    assert "see brief" in messages(path)


def test_table_without_id_column_is_ignored(tmp_path: Path) -> None:
    path = write(tmp_path, "| x | y |\n", header="| Idea | Fact |\n|---|---|\n")
    assert messages(path) == "line 0: no row with an ID in the file"


def test_id_table_without_quote_columns_checks_ids_only(tmp_path: Path) -> None:
    path = write(tmp_path, "| B-M1 | a |\n| B-M1 | b |\n| nope | c |\n", header="| ID | Note |\n|---|---|\n")
    out = messages(path)
    assert "duplicate ID B-M1" in out
    assert "bad ID form" in out
    assert "quote" not in out


def test_escaped_pipe_stays_in_the_cell(tmp_path: Path) -> None:
    path = write(tmp_path, '| B-M1 | A \\| B. | "q" | Part 1, par. 1 | doc |\n')
    assert messages(path) == ""


def test_file_with_no_id_row_fails(tmp_path: Path) -> None:
    path = tmp_path / "req.md"
    path.write_text("# Title\n\nNo table.\n", encoding="utf-8")
    assert "no row with an ID" in messages(path)
    assert spec_lint.main(["--ids", str(path)]) == 1


def test_missing_file_exits_2(tmp_path: Path) -> None:
    assert spec_lint.main(["--ids", str(tmp_path / "none.md")]) == 2


def test_error_line_has_the_line_number(tmp_path: Path) -> None:
    path = write(tmp_path, '| B-M1 | A. | "q" | Part 1, par. 1 | nope |\n')
    assert messages(path).startswith("line 7:")


DECISION_HEADER = "| # | Requirement | Question | Decision |\n|---|---|---|---|\n"


def write_decisions(tmp_path: Path, rows: str, header: str = DECISION_HEADER) -> Path:
    path = tmp_path / "dec.md"
    path.write_text("# Decisions\n\nText.\n\n" + header + rows, encoding="utf-8")
    return path


def decision_messages(path: Path) -> str:
    return "\n".join(spec_lint.lint_decisions(path.read_text(encoding="utf-8")))


@pytest.mark.req("B-M5")
def test_decisions_good_file(tmp_path: Path) -> None:
    path = write_decisions(
        tmp_path,
        "| S2 | R-M2 | Which elements? | 4 elements. |\n| S3 | R-M3 | At the limit? | `[Assumption]` Recent. |\n",
    )
    assert decision_messages(path) == ""
    assert spec_lint.main(["--decisions", str(path)]) == 0


@pytest.mark.req("B-M5")
@pytest.mark.parametrize("empty", ["", "   ", '""', "``", "**"])
def test_decisions_empty_cell_fails(tmp_path: Path, empty: str) -> None:
    path = write_decisions(
        tmp_path, f"| S2 | R-M2 | Which elements? | 4 elements. |\n| S3 | R-M3 | At the limit? | {empty} |\n"
    )
    out = decision_messages(path)
    assert "line 8: S3: empty decision" in out
    assert spec_lint.main(["--decisions", str(path)]) == 1


@pytest.mark.req("B-M5")
def test_decisions_short_row_fails(tmp_path: Path) -> None:
    path = write_decisions(tmp_path, "| S2 | R-M2 | Which elements? |\n")
    assert "S2: empty decision" in decision_messages(path)


@pytest.mark.req("B-M5")
def test_decisions_column_name_is_case_insensitive(tmp_path: Path) -> None:
    header = "| ID | Value | DECISION |\n|---|---|---|\n"
    path = write_decisions(tmp_path, "| S2 | x |  |\n", header=header)
    assert "empty decision" in decision_messages(path)


@pytest.mark.req("B-M5")
def test_decisions_every_table_is_checked(tmp_path: Path) -> None:
    path = write_decisions(
        tmp_path,
        "| S2 | R-M2 | Q | Yes. |\n\nText.\n\n" + DECISION_HEADER + "| S9 | R-M9 | Q |  |\n",
    )
    assert "S9: empty decision" in decision_messages(path)


@pytest.mark.req("B-M5")
def test_decisions_tables_without_decision_column_are_ignored(tmp_path: Path) -> None:
    path = write_decisions(
        tmp_path,
        "| S2 | R-M2 | Q | Yes. |\n\nText.\n\n| Field | Value |\n|---|---|\n| Goal |  |\n",
    )
    assert decision_messages(path) == ""


@pytest.mark.req("B-M5")
def test_decisions_file_with_no_decision_row_fails(tmp_path: Path) -> None:
    path = tmp_path / "dec.md"
    path.write_text("# Title\n\n| a | b |\n|---|---|\n| 1 | 2 |\n", encoding="utf-8")
    assert "no row with a Decision column" in decision_messages(path)
    assert spec_lint.main(["--decisions", str(path)]) == 1


@pytest.mark.req("B-M5")
def test_decisions_missing_file_exits_2(tmp_path: Path) -> None:
    assert spec_lint.main(["--decisions", str(tmp_path / "none.md")]) == 2


@pytest.mark.req("B-M5")
def test_modes_are_exclusive(tmp_path: Path) -> None:
    path = write_decisions(tmp_path, "| S2 | R-M2 | Q | Yes. |\n")
    with pytest.raises(SystemExit):
        spec_lint.main(["--ids", str(path), "--decisions", str(path)])
    with pytest.raises(SystemExit):
        spec_lint.main([])


NFR_HEADER = "| NFR | Target | Measured | Source |\n|---|---|---|---|\n"


def write_nfr(tmp_path: Path, rows: str) -> Path:
    (tmp_path / "eval").mkdir(exist_ok=True)
    (tmp_path / "eval" / "RESULTS.md").write_text("x", encoding="utf-8")
    (tmp_path / "models.yaml").write_text("x", encoding="utf-8")
    path = tmp_path / "arch.md"
    path.write_text("# Arch\n\n" + NFR_HEADER + rows, encoding="utf-8")
    return path


def source_messages(path: Path) -> str:
    return "\n".join(spec_lint.lint_sources(path.read_text(encoding="utf-8"), path.parent))


@pytest.mark.req("B-M23")
def test_sources_good_file(tmp_path: Path) -> None:
    path = write_nfr(
        tmp_path,
        "| Latency | 2 s | 0.9 s | `eval/RESULTS.md` |\n"
        "| Cost | Report | 0 | `eval/RESULTS.md`, `models.yaml` |\n"
        "| Availability | Report | None | expected |\n",
    )
    assert source_messages(path) == ""
    assert spec_lint.main(["--sources", str(path)]) == 0


@pytest.mark.req("B-M23")
@pytest.mark.parametrize("bad", ["", "`eval/none.md`", "the eval", "`models.yaml`, `none.yaml`", "see brief"])
def test_sources_bad_cell_fails(tmp_path: Path, bad: str) -> None:
    path = write_nfr(tmp_path, f"| Latency | 2 s | 0.9 s | {bad} |\n")
    assert "line 5: Latency:" in source_messages(path)
    assert spec_lint.main(["--sources", str(path)]) == 1


@pytest.mark.req("B-M23")
def test_sources_link_to_a_file_is_a_path(tmp_path: Path) -> None:
    path = write_nfr(tmp_path, "| Latency | 2 s | 0.9 s | [results](eval/RESULTS.md) |\n")
    assert source_messages(path) == ""


@pytest.mark.req("B-M23")
def test_sources_file_without_source_table_fails(tmp_path: Path) -> None:
    path = tmp_path / "arch.md"
    path.write_text("# Arch\n\n| a | b |\n|---|---|\n| 1 | 2 |\n", encoding="utf-8")
    assert "no row with a Source column" in source_messages(path)
