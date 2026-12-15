from pathlib import Path

import pytest
import web_trace

pytestmark = pytest.mark.req("R-S4")

SPEC = "| ID | x |\n|---|---|\n| R-M1 | a |\n| R-S4 | b |\n"

GOOD = """import { describe, expect, it, test } from "vitest";

describe("url", () => {
  it("R-S4 joins the parts", () => {
    expect(PATTERN.test("x")).toBe(true);
  });
  test.each([1, 2])("R-M1 case %i", (n) => {
    expect(n).toBeGreaterThan(0);
  });
  it(
    'R-S4 keeps a hash',
    () => {},
  );
});
"""


def put(root: Path, rel: str, text: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    put(tmp_path, "spec/02-compiled-spec.md", SPEC)
    return tmp_path


def test_spec_ids_are_read() -> None:
    assert web_trace.spec_ids(SPEC) == {"R-M1", "R-S4"}


def test_good_titles_have_no_problem() -> None:
    assert web_trace.title_problems(GOOD, {"R-M1", "R-S4"}) == []


@pytest.mark.parametrize(
    ("text", "problem"),
    [
        ('it("joins the parts", () => {});\n', "1: the test title does not start with an R- ID"),
        ('test("R-X9 joins", () => {});\n', "1: R-X9 is not in spec/02-compiled-spec.md"),
        ('it.only("R-S40 joins", () => {});\n', "1: R-S40 is not in spec/02-compiled-spec.md"),
        ("const t = 'x';\n\nit(t, () => {});\n", "3: the test title is not a string literal"),
        ('it("R-S4", () => {});\n', "1: the test title has no text after the R- ID"),
    ],
)
def test_bad_title_is_a_problem(text: str, problem: str) -> None:
    assert web_trace.title_problems(text, {"R-M1", "R-S4"}) == [problem]


def test_scan_reads_test_files_only(repo: Path) -> None:
    put(repo, "web/src/a.test.ts", 'it("no id", () => {});\n')
    put(repo, "web/src/a.ts", 'it("no id", () => {});\n')
    put(repo, "web/packages/ui/b.test.ts", GOOD)
    put(repo, "web/node_modules/x/c.test.ts", 'it("no id", () => {});\n')
    assert web_trace.scan(repo, {"R-M1", "R-S4"}) == [
        "web/src/a.test.ts:1: the test title does not start with an R- ID"
    ]


def test_main_exit_codes(repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    put(repo, "web/src/a.test.ts", GOOD)
    assert web_trace.main(["--root", str(repo)]) == 0
    put(repo, "web/src/b.test.ts", 'it("x", () => {});\n')
    assert web_trace.main(["--root", str(repo)]) == 1
    assert capsys.readouterr().out == "web/src/b.test.ts:1: the test title does not start with an R- ID\n"


def test_main_needs_the_spec(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert web_trace.main(["--root", str(tmp_path)]) == 2
    assert capsys.readouterr().out == "spec/02-compiled-spec.md: cannot read\n"
