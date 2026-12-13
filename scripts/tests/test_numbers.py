import re
from pathlib import Path

import pytest

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
SLIDES = ROOT / "docs" / "presentation" / "slides.md"


GUARDRAILS = ROOT / "docs" / "guardrails.md"
PR_CITE = re.compile(r"(Merged PRs|PRs reviewed by a person|PRs over 300 lines|CI runs|CI failures): (\d+)")
PR_LABELS = {
    "Merged PRs": "Merged PRs, total",
    "PRs reviewed by a person": "PRs reviewed by a person",
    "PRs over 300 lines": "PRs over 300 lines",
    "CI runs": "CI runs",
    "CI failures": "CI failures",
}


def pr_signals(text: str) -> dict[str, str]:
    part = text.split("### Measured PR signals", 1)[1].split("\n### ", 1)[0]
    rows = [line.split("|")[1:3] for line in part.splitlines() if line.startswith("| ") and "---" not in line]
    return {label.strip(): value.strip() for label, value in rows}


@pytest.mark.req("B-M39")
def test_slides_cite_the_measured_pr_signals() -> None:
    signals = pr_signals(GUARDRAILS.read_text(encoding="utf-8"))
    cited = PR_CITE.findall(SLIDES.read_text(encoding="utf-8"))
    assert {label for label, _ in cited} >= {"Merged PRs", "PRs reviewed by a person", "CI runs"}
    for label, value in cited:
        assert signals[PR_LABELS[label]] == value, label


@pytest.mark.req("B-M39")
def test_pr_table_has_the_date_and_the_command() -> None:
    signals = pr_signals(GUARDRAILS.read_text(encoding="utf-8"))
    assert signals["Merged PRs, total"].isdigit()
    assert "gh pr list" in signals["Commands"]
    assert re.match(r"\d{4}-\d{2}-\d{2}", signals["Date"])
