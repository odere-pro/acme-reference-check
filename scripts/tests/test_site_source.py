import re

import pytest
from site_source import PAGES, PARTS, ROOT, TALK_MINUTES, author_rows, prose, read, read_minutes, repo_url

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
    assert TALK_MINUTES == {"index": 3, "try": 10, "architecture": 7}
    assert [name for name, _ in PARTS[:3]] == list(TALK_MINUTES)
