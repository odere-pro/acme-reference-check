from pathlib import Path

import pytest
from diagrams import DIAGRAMS, OUT, PAD, Box, Message, Note, checked, padding, sequence

pytestmark = pytest.mark.req("B-M40")


def test_each_committed_diagram_equals_the_generated_one() -> None:
    for name, draw in DIAGRAMS.items():
        assert (OUT / f"{name}.svg").read_text(encoding="utf-8") == draw(), name


def test_a_box_with_too_little_padding_is_refused() -> None:
    box = Box(0, 0, 60, 40, "A title that is too long")
    assert padding(box) < PAD
    with pytest.raises(ValueError, match="padding"):
        checked([box], [])


def test_a_label_wider_than_its_lanes_is_refused() -> None:
    lanes = (("A", "one", "svc"), ("B", "two", "svc"))
    with pytest.raises(ValueError, match="wider"):
        sequence("t", lanes, (Message(0, 1, "a label that is much too long for the gap"),), 170)


def test_a_sequence_has_its_lanes_notes_and_a_fault_arrow() -> None:
    lanes = (("A", "one", "svc"), ("B", "two", "svc"))
    svg = sequence("t", lanes, (Message(0, 1, "go"), Message(1, 0, "fault", red=True), Note(0, "Done")), 170)
    assert svg.count("<rect") >= 3
    assert 'marker-end="url(#r)"' in svg


def test_no_doc_holds_a_mermaid_block() -> None:
    root = OUT.parents[1]
    found = [p for p in (root / "docs").rglob("*.md") if "```mermaid" in p.read_text(encoding="utf-8")]
    assert found == [] and Path(root / "README.md").read_text(encoding="utf-8").count("```mermaid") == 0
