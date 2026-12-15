import re
import subprocess
from pathlib import Path

import pytest
from site_source import PAGES, PARTS, ROOT, TALK_MINUTES, author_rows, prose, read, read_minutes, repo_url
from site_widgets import TODO_GROUPS, TODO_POINTED, todo_rows

pytestmark = pytest.mark.req("R-S4")


def test_each_part_has_its_file() -> None:
    assert [name for name, _ in PARTS if not (ROOT / PAGES / f"{name}.md").is_file()] == []


def test_each_page_has_450_words_of_prose_or_less() -> None:
    for name, _ in PARTS:
        words = len(re.findall(r"[A-Za-z][\w'-]*", prose(read(f"{PAGES}/{name}.md"))))
        assert words <= 450, f"{name}: {words} words"


def test_each_nfr_cell_has_200_characters_or_less() -> None:
    text = read("docs/architecture.md")
    table = text[text.index("| NFR | Target and measured |") : text.index("### NFR sources")]
    cells = [row.split("|")[2].strip() for row in table.splitlines()[2:] if row.startswith("|")]
    assert len(cells) >= 9
    assert [c for c in cells if len(c) > 200] == []


def test_prose_skips_the_widgets_the_code_blocks_and_the_tables() -> None:
    assert prose("Text {{tiles}}\n```\ncode\n```\n| a | b |\nmore").split() == ["Text", "more"]


def test_the_read_minutes_round_up_and_are_1_or_more() -> None:
    assert read_minutes("word") == 1
    assert read_minutes("word " * 201) == 2


def test_the_author_rows_name_the_repo() -> None:
    assert [name for name, _ in author_rows()] == ["LinkedIn", "Blog", "GitHub"]
    assert repo_url().startswith("https://github.com/")


def test_read_drops_the_frontmatter_and_the_comments() -> None:
    text = read(f"{PAGES}/index.md")
    assert not text.startswith("---")
    assert "<!--" not in text


def test_the_brief_parts_keep_the_talk_minutes_of_the_brief() -> None:
    assert TALK_MINUTES == {"index": 3, "try": 10, "architecture": 7, "built": 4, "practices": 6}
    assert [name for name, _ in PARTS[:5]] == list(TALK_MINUTES)


def test_next_steps_collect_each_todo_file_and_each_item() -> None:
    folders = [folder for _, group in TODO_GROUPS for folder in group]
    tracked = subprocess.run(["git", "ls-files", "*TODO.md"], cwd=ROOT, capture_output=True, text=True, check=True)
    files = ["" if line == "TODO.md" else str(Path(line).parent) for line in tracked.stdout.split()]
    assert sorted(folders + list(TODO_POINTED)) == sorted(files)
    root = (ROOT / "TODO.md").read_text(encoding="utf-8")
    assert [f for f in TODO_POINTED if f"]({f}/TODO.md)" not in root] == []
    empty = [folder for folder in folders if not todo_rows(folder)]
    closed = [
        folder
        for folder in folders
        if "**Bottom line:** 0 open items." in (ROOT / folder / "TODO.md").read_text(encoding="utf-8")
    ]
    assert empty == closed
