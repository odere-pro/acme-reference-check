from pathlib import Path

import pytest
import structure_lint

pytestmark = pytest.mark.req("B-M34")

GOOD_AGENTS = "# x\n\n**Bottom line:** x.\n\n## Why\n\nx\n\n## How\n\nx\n"
FIXED = ["", "src", "data", "eval", "spec", "docs", "scripts", "ops", "web"]


def put(root: Path, rel: str, text: str = "x\n") -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


@pytest.fixture
def tree(tmp_path: Path) -> Path:
    for folder in FIXED:
        put(tmp_path, f"{folder}/AGENTS.md".lstrip("/"), GOOD_AGENTS)
    put(tmp_path, "src/gateway/__init__.py", "")
    put(tmp_path, "src/gateway/AGENTS.md", GOOD_AGENTS)
    put(tmp_path, "src/gateway/tests/test_gateway.py")
    return tmp_path


def test_good_tree_has_no_problem(tree: Path) -> None:
    assert structure_lint.lint(tree) == []


def test_main_exit_codes(tree: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert structure_lint.main(["--root", str(tree)]) == 0
    (tree / "scripts" / "AGENTS.md").unlink()
    assert structure_lint.main(["--root", str(tree)]) == 1
    assert capsys.readouterr().out == "scripts/AGENTS.md: missing\n"


@pytest.mark.parametrize("folder", ["", "src", "data", "eval", "spec", "docs", "scripts", "ops", "web", "src/gateway"])
def test_missing_agents_file_is_a_problem(tree: Path, folder: str) -> None:
    (tree / folder / "AGENTS.md").unlink()
    label = f"{folder}/AGENTS.md" if folder else "AGENTS.md"
    assert structure_lint.lint(tree) == [f"{label}: missing"]


def test_agents_needs_bottom_line_and_headings(tree: Path) -> None:
    put(tree, "data/AGENTS.md", "# data\n\nBottom line: x\n")
    assert structure_lint.lint(tree) == [
        "data/AGENTS.md: no line that starts with **Bottom line:**",
        "data/AGENTS.md: no heading ## Why",
        "data/AGENTS.md: no heading ## How",
    ]


def test_dot_folders_are_skipped(tree: Path) -> None:
    put(tree, ".venv/tests/helper.py")
    put(tree, ".hidden/prompts/x.md")
    put(tree, ".hidden/TODO.md")
    assert structure_lint.lint(tree) == []


@pytest.mark.req("R-S4")
def test_web_needs_agents_file(tree: Path) -> None:
    (tree / "web" / "AGENTS.md").unlink()
    assert structure_lint.lint(tree) == ["web/AGENTS.md: missing"]


@pytest.mark.req("R-S4")
def test_node_modules_are_skipped(tree: Path) -> None:
    put(tree, "web/node_modules/pkg/TODO.md")
    put(tree, "web/node_modules/pkg/tests/helper.py")
    put(tree, "web/node_modules/pkg/prompts/x.md")
    assert structure_lint.lint(tree) == []


def test_folder_without_init_is_not_a_feature(tree: Path) -> None:
    put(tree, "src/notes/readme.txt")
    assert structure_lint.lint(tree) == []


def test_feature_needs_a_test_file(tree: Path) -> None:
    (tree / "src/gateway/tests/test_gateway.py").unlink()
    assert structure_lint.lint(tree) == ["src/gateway/tests: no test_*.py file"]


def test_feature_with_data_file_only_has_no_test(tree: Path) -> None:
    (tree / "src/gateway/tests/test_gateway.py").unlink()
    put(tree, "src/gateway/tests/data.json")
    assert structure_lint.lint(tree) == ["src/gateway/tests: no test_*.py file"]


def test_tests_folder_allows_only_test_modules_and_data(tree: Path) -> None:
    put(tree, "src/gateway/tests/data.json")
    put(tree, "src/gateway/tests/fixtures/planted.json")
    assert structure_lint.lint(tree) == []
    put(tree, "src/gateway/tests/conftest.py")
    put(tree, "scripts/tests/test_a.py")
    put(tree, "scripts/tests/helper.py")
    assert structure_lint.lint(tree) == [
        "scripts/tests/helper.py: only test_*.py files are allowed in a tests folder",
        "src/gateway/tests/conftest.py: only test_*.py files are allowed in a tests folder",
    ]


def test_todo_needs_agents_in_the_same_folder(tree: Path) -> None:
    empty = "# TODO: x\n\n**Bottom line:** 0 open items. Remove an item when it is done.\n\n"
    empty += "| Item | Why it is open | Who decides |\n|---|---|---|\n"
    put(tree, "scripts/TODO.md", empty)
    assert structure_lint.lint(tree) == []
    put(tree, "docs/adr/TODO.md", empty)
    assert structure_lint.lint(tree) == ["docs/adr/TODO.md: no AGENTS.md in the same folder"]


def test_prompt_folder_is_allowed_only_in_extract(tree: Path) -> None:
    put(tree, "src/extract/prompts/extract@v1.md")
    assert structure_lint.lint(tree) == []
    put(tree, "src/gateway/prompts/gateway@v1.md")
    assert structure_lint.lint(tree) == [
        "src/gateway/prompts: a folder named prompts is allowed only at src/extract/prompts"
    ]


def test_prompt_file_needs_a_version_in_its_name(tree: Path) -> None:
    put(tree, "src/extract/prompts/extract.md")
    assert structure_lint.lint(tree) == ["src/extract/prompts/extract.md: the name has no @v"]


@pytest.mark.parametrize("old", list(structure_lint.BANNED_PATHS))
def test_old_folder_is_a_problem(tree: Path, old: str) -> None:
    (tree / old).mkdir(parents=True)
    assert f"{old}: this folder must not exist" in structure_lint.lint(tree)


def test_rules_folder_under_src_is_not_old(tree: Path) -> None:
    put(tree, "src/rules/__init__.py", "")
    put(tree, "src/rules/AGENTS.md", GOOD_AGENTS)
    put(tree, "src/rules/tests/test_rules.py")
    assert structure_lint.lint(tree) == []


TODO_HEAD = "# TODO: x\n\n**Bottom line:** {count}. Remove an item when it is done.\n\n"
TODO_TABLE = "| Item | Why it is open | Who decides |\n|---|---|---|\n"
ROW = "| Do a thing | It is not done | owner |\n"


def todo(count: str, rows: int, intro: str = "") -> str:
    return TODO_HEAD.format(count=count) + intro + TODO_TABLE + ROW * rows


@pytest.mark.parametrize(
    ("count", "rows", "intro"),
    [("0 open items", 0, ""), ("1 open item", 1, ""), ("2 open items", 2, "Some text.\n\n")],
)
def test_todo_with_a_true_count_has_no_problem(tree: Path, count: str, rows: int, intro: str) -> None:
    put(tree, "scripts/TODO.md", "---\ndescription: x\n---\n\n" + todo(count, rows, intro))
    assert structure_lint.lint(tree) == []


@pytest.mark.parametrize(
    ("text", "problem"),
    [
        (todo("2 open items", 1), "the Bottom line gives 2 open items, and the table has 1 row"),
        (todo("0 open items", 1), "the Bottom line gives 0 open items, and the table has 1 row"),
        (todo("1 open items", 1), "no line **Bottom line:** N open items. Remove an item when it is done."),
        (todo("2 open item", 2), "no line **Bottom line:** N open items. Remove an item when it is done."),
        ("# TODO: x\n\n" + TODO_TABLE + ROW, "no line **Bottom line:** N open items. Remove an item when it is done."),
        (TODO_HEAD.format(count="1 open item") + ROW, "no table header | Item | Why it is open | Who decides |"),
        (
            TODO_HEAD.format(count="1 open item") + "| Item | Why | Who |\n|---|---|---|\n" + ROW,
            "no table header | Item | Why it is open | Who decides |",
        ),
    ],
)
def test_todo_with_a_wrong_count_or_format_is_a_problem(tree: Path, text: str, problem: str) -> None:
    put(tree, "scripts/TODO.md", text)
    assert structure_lint.lint(tree) == [f"scripts/TODO.md: {problem}"]


OFF_LINE = "<!-- lint-style: off reason -->"


@pytest.mark.parametrize("place", ["docs/note.md", "src/gateway/AGENTS.md", "README.md"])
def test_a_style_lint_opt_out_in_a_markdown_file_is_a_problem(tree: Path, place: str) -> None:
    put(tree, place, GOOD_AGENTS + "\n" + OFF_LINE + "\n")
    assert structure_lint.lint(tree) == [f"{place}: a lint-style opt-out line (hard rule 14)"]


@pytest.mark.parametrize(
    ("place", "text"),
    [
        ("docs/note.md", "No file has the line `lint-style: off`.\n"),
        ("docs/adr/0006-x.md", "No gate stops a `lint-style: off` line in a hand-written file.\n"),
        ("scripts/tests/test_site.py", 'assert "<!-- lint-style: off" not in text\n'),
        (".hidden/note.md", OFF_LINE + "\n"),
    ],
)
def test_a_mention_of_the_opt_out_is_not_an_opt_out(tree: Path, place: str, text: str) -> None:
    put(tree, place, text)
    assert structure_lint.lint(tree) == []
