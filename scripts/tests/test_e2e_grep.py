import re
from pathlib import Path

import e2e_grep
import pytest

pytestmark = pytest.mark.req("R-S7")


@pytest.mark.parametrize(
    "plan",
    [
        None,
        [],
        {"e2e": ["@page:home"]},
        {"full": True, "e2e": ["@page:home"]},
        {"full": False, "e2e": ["all"]},
        {"full": False, "e2e": "@page:home"},
        {"full": False, "e2e": ["@other:x"]},
        {"full": False, "e2e": [3]},
    ],
)
def test_unknown_or_full_plan_runs_all(plan: object) -> None:
    assert e2e_grep.selection(plan) == "all"


def test_empty_list_selects_none() -> None:
    assert e2e_grep.selection({"full": False, "e2e": []}) == "none"


def test_tags_match_whole_tags_only() -> None:
    grep = re.compile(e2e_grep.selection({"full": False, "e2e": ["@page:docs-dx", "@page:home", "@page:docs-dx"]}))
    assert grep.search("R-S6 x @page:docs @page:docs-dx")
    assert grep.search("R-S4 y @page:home @page:docs")
    assert not grep.search("R-S6 z @page:docs-dx-more")
    assert not grep.search("R-S6 z @page:home-x")


def test_main_reads_the_plan_file(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    plan = tmp_path / "plan.json"
    plan.write_text('{"full": false, "e2e": []}', encoding="utf-8")
    assert e2e_grep.main([str(plan)]) == 0
    assert capsys.readouterr().out == "none\n"


def test_missing_or_broken_file_runs_all(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    broken = tmp_path / "broken.json"
    broken.write_text("{", encoding="utf-8")
    for path in (tmp_path / "missing.json", broken):
        e2e_grep.main([str(path)])
    assert capsys.readouterr().out == "all\nall\n"
