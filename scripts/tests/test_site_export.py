import csv
import io
import json
import re
from pathlib import Path

import pytest
import yaml
from site_data import all_csv
from site_export import DATASETS, export, main
from site_source import PAGES, PARTS

from bundle.adapter import load_bundle
from pipeline import Output
from privacy.mask import mask

pytestmark = pytest.mark.req("R-S4")

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
NAMES = ("Anna", "Jesper", "Fatima", "Oskar", "Li")


@pytest.fixture(scope="module")
def out(tmp_path_factory: pytest.TempPathFactory) -> Path:
    folder = tmp_path_factory.mktemp("data")
    export(folder)
    return folder


def load(out: Path, name: str) -> object:
    return json.loads((out / f"{name}.json").read_text(encoding="utf-8"))


def test_the_export_writes_one_json_file_for_each_dataset(out: Path) -> None:
    assert sorted(p.stem for p in out.glob("*.json")) == sorted(DATASETS)


def test_the_export_writes_no_csv_file(out: Path) -> None:
    assert list(out.glob("*.json")) and list(out.glob("*.csv")) == []


def test_each_table_is_written_as_json_rows(out: Path) -> None:
    for name, text in all_csv(ROOT).items():
        assert load(out, name) == list(csv.DictReader(io.StringIO(text)))


def test_the_openapi_file_has_the_check_path_and_no_example_body(out: Path) -> None:
    schema = load(out, "openapi")
    assert isinstance(schema, dict)
    assert "/v1/check" in schema["paths"]
    assert '"examples"' not in json.dumps(schema)


def test_the_api_example_is_the_saved_result_of_the_bundle_that_the_call_sends(out: Path) -> None:
    usage = load(out, "usage")
    assert isinstance(usage, dict)
    sent = re.search(r"@(\S+)", usage["api_call"])
    assert sent is not None
    assert f"refgap check {sent.group(1)}" in (ROOT / "site" / "demo" / "step-1.txt").read_text(encoding="utf-8")
    assert Output.model_validate_json(usage["api_result"]).findings
    assert usage["api_statuses"].startswith("| Status | Body |")
    assert "| 503 |" in usage["api_statuses"]


def test_the_make_rows_are_the_targets_of_the_makefile(out: Path) -> None:
    targets = re.findall(r"^([\w-]+):.*?## ", (ROOT / "Makefile").read_text(encoding="utf-8"), re.M)
    rows = load(out, "make")
    assert isinstance(rows, list)
    assert [r["target"] for r in rows] == targets
    assert all(r["help"] for r in rows)


def test_the_cli_rows_hold_each_option(out: Path) -> None:
    cli = load(out, "cli")
    assert isinstance(cli, dict)
    options = {r["option"] for r in cli["options"]}
    assert {"bundle", "--checklist", "--models", "--audit", "--user", "none"} <= options
    assert "refgap-api" in {r["command"] for r in cli["options"]}
    assert not [r for r in cli["options"] if str(ROOT) in r["default"]]


def test_the_pulls_start_with_the_default_local_model(out: Path) -> None:
    raw = yaml.safe_load((ROOT / "models.yaml").read_text(encoding="utf-8"))
    pulls = load(out, "pulls")
    assert isinstance(pulls, dict)
    assert pulls["primary"] == raw["models"][raw["routes"]["local"]["default_model"]]["id"]
    assert pulls["primary"] not in pulls["others"]


def test_each_faq_question_of_the_faq_doc_is_exported(out: Path) -> None:
    text = (ROOT / "docs" / "faq.md").read_text(encoding="utf-8")
    items = load(out, "faq")
    assert isinstance(items, list)
    assert len(items) == len(re.findall(r"^\*\*(.+?)\*\*\n", text, re.M))
    assert [i["number"] for i in items] == list(range(1, len(items) + 1))
    assert {i["role"] for i in items} == set(re.findall(r"^## (.+)$", text, re.M))


def test_each_note_is_the_masked_text_of_its_bundle(out: Path) -> None:
    cases = yaml.safe_load((ROOT / "eval" / "cases.yaml").read_text(encoding="utf-8"))["cases"]
    notes = load(out, "notes")
    assert isinstance(notes, dict)
    assert sorted(notes) == sorted(c["id"] for c in cases)
    for case in cases:
        referral = load_bundle(ROOT / case["bundle"])
        assert notes[case["id"]]["text"] == mask(referral.text, referral.identity).text
        assert [n for n in referral.identity.names if n in json.dumps(notes[case["id"]])] == []
    assert "[NAME-1]" in json.dumps(notes)


def test_each_note_holds_its_bundle_with_each_identity_value_masked(out: Path) -> None:
    cases = yaml.safe_load((ROOT / "eval" / "cases.yaml").read_text(encoding="utf-8"))["cases"]
    notes = load(out, "notes")
    assert isinstance(notes, dict)
    for case in cases:
        identity = load_bundle(ROOT / case["bundle"]).identity
        shown = notes[case["id"]]["bundle"]
        assert json.loads(shown)["entry"]
        values = [*identity.names, *identity.pnrs, *identity.phones, *identity.addresses]
        assert [v for v in values if v.strip() and v in shown] == []
    assert "[PNR-1]" in json.dumps(notes)


def test_the_author_data_names_the_repo_and_each_link(out: Path) -> None:
    author = load(out, "author")
    assert isinstance(author, dict)
    assert author["repo"].startswith("https://github.com/") and author["branch"] == "main"
    assert [link["name"] for link in author["links"]] == ["LinkedIn", "Blog", "GitHub"]


def test_the_parts_follow_the_page_order_and_each_has_a_file(out: Path) -> None:
    parts = load(out, "parts")
    assert isinstance(parts, list)
    assert [p["name"] for p in parts] == [name for name, _ in PARTS]
    assert all((ROOT / PAGES / f"{p['name']}.md").is_file() and p["minutes"] >= 1 for p in parts)


def test_the_architecture_data_holds_the_latency_target_and_the_nfr_table(out: Path) -> None:
    arch = load(out, "architecture")
    text = (ROOT / "docs" / "architecture.md").read_text(encoding="utf-8")
    assert isinstance(arch, dict)
    assert f"Target {arch['latency_target_s']:g} s or less" in text
    assert "| NFR | Target and measured |" in arch["nfr"]["table"] and arch["nfr"]["table"].strip() in text
    assert arch["nfr"]["sources"] and all((ROOT / p).exists() for p in arch["nfr"]["sources"])


def test_the_architecture_data_holds_the_patterns_and_the_sidecar(out: Path) -> None:
    arch = load(out, "architecture")
    assert isinstance(arch, dict)
    patterns = (ROOT / "docs" / "patterns.md").read_text(encoding="utf-8")
    design = (ROOT / "docs" / "system-design.md").read_text(encoding="utf-8")
    assert arch["patterns"].startswith("|") and arch["patterns"].splitlines()[0] in patterns
    assert arch["pattern_why"].startswith("| Pattern | Why | Decision |")
    assert arch["sidecar"].strip() and arch["sidecar"].strip().splitlines()[0] in design


def test_the_data_review_holds_the_statuses(out: Path) -> None:
    review = load(out, "data_review")
    assert isinstance(review, dict)
    assert review["statuses"][:2] == ["present", "missing"]


def test_the_usage_parts_come_from_the_usage_doc(out: Path) -> None:
    usage = load(out, "usage")
    text = (ROOT / "docs" / "usage.md").read_text(encoding="utf-8")
    assert isinstance(usage, dict) and set(usage) == {"tests", "api_statuses", "api_call", "api_result"}
    copied = [part for name, part in usage.items() if name != "api_result"]
    assert all(part.strip() and part.strip() in text for part in copied)


def test_no_export_file_names_a_team_member(out: Path) -> None:
    for path in sorted(out.iterdir()):
        text = path.read_text(encoding="utf-8")
        assert [n for n in NAMES if re.search(rf"\b{n}\b", text)] == [], path.name


def test_the_export_removes_old_data_files_only_when_asked(tmp_path: Path) -> None:
    (tmp_path / "old.json").write_text("[]", encoding="utf-8")
    (tmp_path / "old.csv").write_text("a\n", encoding="utf-8")
    export(tmp_path)
    assert (tmp_path / "old.json").exists()
    export(tmp_path, clean=True)
    assert not (tmp_path / "old.json").exists() and not (tmp_path / "old.csv").exists()


def test_main_prints_the_count_and_the_folder(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--out", str(tmp_path)]) == 0
    assert capsys.readouterr().out == f"site_export: {len(list(tmp_path.iterdir()))} files in {tmp_path}\n"
