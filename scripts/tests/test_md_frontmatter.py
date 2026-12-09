import subprocess
from pathlib import Path

import md_frontmatter
import pytest

pytestmark = pytest.mark.req("R02-frontmatter")

GOOD = (
    '---\ndescription: "Holds the rules of the repo."\ntags: [agents, root]\n'
    "timestamp: 2026-12-08T15:21:16Z\n---\n\n# Title\n"
)
CONFIG = '[project]\napps = ["."]\n\n[lints]\nste_level = 1\nste_glossary = ["AGENTS"]\n'
STAMP_TIME = "2026-12-08T15:21:16Z"


def make(tmp_path: Path, files: dict[str, str]) -> Path:
    (tmp_path / "devkit.toml").write_text(CONFIG, encoding="utf-8")
    for name, text in files.items():
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    return tmp_path


def problems(tmp_path: Path, text: str, name: str = "a.md") -> list[str]:
    return md_frontmatter.check(make(tmp_path, {name: text}))


def test_good_block_has_no_problem(tmp_path: Path) -> None:
    assert problems(tmp_path, GOOD) == []


def test_file_without_block_is_reported(tmp_path: Path) -> None:
    assert problems(tmp_path, "# Title\n") == ["a.md: frontmatter: line 1 must be ---"]


def test_blank_line_before_the_block_is_reported(tmp_path: Path) -> None:
    assert problems(tmp_path, "\n" + GOOD) == ["a.md: frontmatter: line 1 must be ---"]


def test_exempt_file_needs_no_block(tmp_path: Path) -> None:
    assert problems(tmp_path, "## What\n", ".github/pull_request_template.md") == []


def test_generated_ai_inventory_needs_no_block(tmp_path: Path) -> None:
    assert problems(tmp_path, "# AI inventory\n", "docs/ai-inventory.md") == []


def test_other_file_under_the_github_folder_is_not_exempt(tmp_path: Path) -> None:
    assert problems(tmp_path, "## What\n", ".github/other.md") != []


def test_keys_in_the_wrong_order_are_reported(tmp_path: Path) -> None:
    text = GOOD.replace(f"timestamp: {STAMP_TIME}\n", "").replace("tags:", f"timestamp: {STAMP_TIME}\ntags:")
    assert "frontmatter: the keys are not exactly" in problems(tmp_path, text)[0]


def test_missing_blank_line_after_the_block_is_reported(tmp_path: Path) -> None:
    out = problems(tmp_path, GOOD.replace("---\n\n# Title", "---\n# Title"))
    assert out == ["a.md: frontmatter: one blank line, then content, must follow the closing fence"]


def test_two_blank_lines_after_the_block_are_reported(tmp_path: Path) -> None:
    assert len(problems(tmp_path, GOOD.replace("---\n\n# Title", "---\n\n\n# Title"))) == 1


def test_description_without_a_period_is_reported(tmp_path: Path) -> None:
    assert problems(tmp_path, GOOD.replace("repo.", "repo")) == ["a.md: description: must end with a period"]


def test_description_over_200_characters_is_reported(tmp_path: Path) -> None:
    out = problems(tmp_path, GOOD.replace("Holds the rules of the repo.", "Holds rules. " * 16))
    assert any("has 208 characters" in line for line in out)


def test_empty_description_is_reported(tmp_path: Path) -> None:
    out = problems(tmp_path, GOOD.replace("Holds the rules of the repo.", ""))
    assert any("has 0 characters" in line for line in out)


def test_description_in_single_quotes_is_reported(tmp_path: Path) -> None:
    out = problems(tmp_path, GOOD.replace('"Holds the rules of the repo."', "'Holds the rules of the repo.'"))
    assert out[0].startswith("a.md: description: must be one line")


def test_description_that_breaks_the_ste_rules_is_reported(tmp_path: Path) -> None:
    out = problems(tmp_path, GOOD.replace("Holds the rules of the repo.", "It should hold the rules."))
    assert any("ST-05" in line for line in out)


def test_tag_outside_the_list_is_reported(tmp_path: Path) -> None:
    out = problems(tmp_path, GOOD.replace("[agents, root]", "[agents, other]"))
    assert out == ["a.md: tags: 'other' is not in the tag list"]


def test_upper_case_tag_is_reported(tmp_path: Path) -> None:
    assert len(problems(tmp_path, GOOD.replace("[agents, root]", "[Agents]"))) == 1


def test_duplicate_tag_is_reported(tmp_path: Path) -> None:
    out = problems(tmp_path, GOOD.replace("[agents, root]", "[agents, agents]"))
    assert out == ["a.md: tags: has a duplicate tag"]


def test_six_tags_are_reported(tmp_path: Path) -> None:
    out = problems(tmp_path, GOOD.replace("[agents, root]", "[agents, root, src, cli, bundle, audit]"))
    assert out == ["a.md: tags: has 6 tags, must have 1 to 5"]


def test_empty_tags_are_reported(tmp_path: Path) -> None:
    assert problems(tmp_path, GOOD.replace("[agents, root]", "[]")) == ["a.md: tags: has 0 tags, must have 1 to 5"]


def test_timestamp_with_an_offset_is_reported(tmp_path: Path) -> None:
    out = problems(tmp_path, GOOD.replace(STAMP_TIME, "2026-12-08T16:21:16+01:00"))
    assert out[0].startswith("a.md: timestamp: '2026-12-08T16:21:16+01:00' is not a real UTC time")


def test_timestamp_that_is_not_a_real_time_is_reported(tmp_path: Path) -> None:
    assert len(problems(tmp_path, GOOD.replace(STAMP_TIME, "2026-13-40T25:61:61Z"))) == 1


def test_tag_list_has_no_injection_tag_and_only_lower_case() -> None:
    assert all(tag == tag.lower() and " " not in tag for tag in md_frontmatter.TAGS)
    assert "injection" not in md_frontmatter.TAGS


def test_main_check_exits_1_and_prints_one_line_for_each_problem(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = make(tmp_path, {"a.md": "# Title\n", "b.md": GOOD})
    assert md_frontmatter.main(["check", "--root", str(root)]) == 1
    assert capsys.readouterr().out == "a.md: frontmatter: line 1 must be ---\n"


def test_main_check_exits_0_for_good_files(tmp_path: Path) -> None:
    assert md_frontmatter.main(["check", "--root", str(make(tmp_path, {"b.md": GOOD}))]) == 0


def repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, files: dict[str, str]) -> Path:
    root = make(tmp_path, files)
    monkeypatch.chdir(root)
    monkeypatch.setenv("GIT_COMMITTER_DATE", "2026-12-08T10:00:00+01:00")
    identity = ["-c", "user.name=tester", "-c", "user.email=tester", "-c", "commit.gpgsign=false"]
    subprocess.run(["git", "init", "-q"], check=True)
    subprocess.run(["git", "add", "-A"], check=True)
    subprocess.run(["git", *identity, "commit", "-q", "-m", "first"], check=True)
    return root


def test_stamp_adds_a_block_with_the_given_time(tmp_path: Path) -> None:
    path = make(tmp_path, {"a.md": "# Title\n"}) / "a.md"
    argv = ["stamp", str(path), "--description", "Holds a title.", "--tags", "docs,root", "--timestamp", STAMP_TIME]
    assert md_frontmatter.main(argv) == 0
    assert path.read_text(encoding="utf-8") == (
        f'---\ndescription: "Holds a title."\ntags: [docs, root]\ntimestamp: {STAMP_TIME}\n---\n\n# Title\n'
    )


def test_stamp_refuses_a_file_that_has_a_block(tmp_path: Path) -> None:
    path = make(tmp_path, {"a.md": GOOD}) / "a.md"
    argv = ["stamp", str(path), "--description", "Holds a title.", "--tags", "docs", "--timestamp", STAMP_TIME]
    assert md_frontmatter.main(argv) == 1
    assert path.read_text(encoding="utf-8") == GOOD


def test_stamp_refuses_a_bad_description_and_leaves_the_file(tmp_path: Path) -> None:
    path = make(tmp_path, {"a.md": "# Title\n"}) / "a.md"
    argv = ["stamp", str(path), "--description", "No period", "--tags", "docs", "--timestamp", STAMP_TIME]
    assert md_frontmatter.main(argv) == 1
    assert path.read_text(encoding="utf-8") == "# Title\n"


def test_stamp_takes_the_first_commit_time_in_utc(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = repo(tmp_path, monkeypatch, {"a.md": "# Title\n"})
    assert md_frontmatter.first_commit_time(root / "a.md") == "2026-12-08T09:00:00Z"


def test_stamp_takes_the_clock_for_a_file_that_git_does_not_know(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = repo(tmp_path, monkeypatch, {"a.md": "# Title\n"})
    (root / "new.md").write_text("# New\n", encoding="utf-8")
    assert md_frontmatter.main(["stamp", "new.md", "--description", "Holds a note.", "--tags", "docs"]) == 0
    assert md_frontmatter.check(root) == ["a.md: frontmatter: line 1 must be ---"]


def test_restore_puts_the_committed_block_back(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = repo(tmp_path, monkeypatch, {"a.md": GOOD})
    (root / "a.md").write_text("# Rewritten\n", encoding="utf-8")
    assert md_frontmatter.main(["restore", "a.md"]) == 0
    assert (root / "a.md").read_text(encoding="utf-8") == GOOD.split("# Title")[0] + "# Rewritten\n"


def test_restore_changes_nothing_when_the_block_is_there(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = repo(tmp_path, monkeypatch, {"a.md": GOOD})
    text = GOOD + "More text.\n"
    (root / "a.md").write_text(text, encoding="utf-8")
    assert md_frontmatter.main(["restore", "a.md"]) == 0
    assert (root / "a.md").read_text(encoding="utf-8") == text


def test_restore_reports_a_committed_file_without_a_block(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = repo(tmp_path, monkeypatch, {"a.md": "# Title\n"})
    (root / "a.md").write_text("# Other\n", encoding="utf-8")
    assert md_frontmatter.main(["restore", "a.md"]) == 1
