import json
import re
import subprocess
from html.parser import HTMLParser
from pathlib import Path

import pytest
from build_site import PARTS, build, prose, read
from site_data import all_csv

pytestmark = pytest.mark.req("B-M40")

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())


@pytest.fixture(scope="module")
def site(tmp_path_factory: pytest.TempPathFactory) -> Path:
    out = tmp_path_factory.mktemp("site")
    build(out)
    return out


NAMES = ("Anna", "Jesper", "Fatima", "Oskar", "Li")
BRIEF_WORDS = {
    "index": ("How the prototype tests the idea", "North star metric", "Business problem", "Why this idea"),
    "try": ("install uv ollama gitleaks", "pull gemma4", "refgap check", "Start the API server"),
    "data": ("The cases", "Each eval metric", "note-case-01"),
    "architecture": ("AI Gateway", "FHIR", "HL7", "ADR 0001", "NFR", "Monitor", 'id="figure-data-flow"'),
    "built": ("Where AI was wrong", "What I did not let AI do", "Tools"),
    "practices": ("Senior developer with large PRs", "Tester", "UX designer", "Full-stack developer", "Signals"),
    "docs": ("/v1/check", "OpenAPI", "make check", "Read more"),
}


PART_START = re.compile(r'<section class="part" id="[^"]+" data-part="\d+">')


def page(site: Path) -> str:
    return (site / "index.html").read_text(encoding="utf-8")


def parts(site: Path) -> dict[str, str]:
    text = page(site)
    chunks = PART_START.split(text[: text.index("</main>")])[1:]
    assert len(chunks) == len(PARTS)
    return {name: chunk for (name, _label), chunk in zip(PARTS, chunks, strict=True)}


def part(site: Path, name: str) -> str:
    return parts(site)[name]


def test_the_site_is_one_page_with_9_parts(site: Path) -> None:
    assert [label for _, label in PARTS][-4:] == ["Docs", "FAQ", "Data set explorer", "Next steps"]
    assert sorted(f.name for f in site.glob("*.html")) == ["index.html"]
    text = page(site)
    assert '<header class="top' not in text and 'id="prev"' not in text and 'class="slide"' not in text
    assert "Synthetic data only" in text
    assert "Built by" not in text and "└" not in text


def test_the_left_sidebar_lists_only_the_parts(site: Path) -> None:
    text = page(site)
    nav = text[text.index('<nav class="parts"') : text.index("</nav>")]
    labels = re.findall(r'<a href="#([^"]+)" data-part="(\d)">\d ([^<]+?) · \d+ min</a>', nav)
    assert [label for _, _, label in labels] == [label for _, label in PARTS]
    assert all(f'<section class="part" id="{anchor}"' in text for anchor, _, _ in labels)


def test_the_right_sidebar_lists_the_sections_of_each_part(site: Path) -> None:
    text = page(site)
    for number, (name, _label) in enumerate(PARTS, 1):
        toc = re.search(rf'<ol class="toc[^"]*" data-part="{number}"[^>]*>(.*?)</ol>', text)
        assert toc, name
        links = re.findall(r'<a href="#([^"]+)">', toc.group(1))
        ids = re.findall(r'<section class="section" id="([^"]+)">', part(site, name))
        assert links and links == ids, name


def test_each_id_on_the_page_is_unique(site: Path) -> None:
    ids = re.findall(r' id="([^"]+)"', page(site))
    assert len(ids) == len(set(ids))


def test_each_part_opens_with_its_kicker(site: Path) -> None:
    for number, (name, label) in enumerate(PARTS, 1):
        assert re.search(rf'<p class="kicker">{number} · {label} · \d+ min</p>', part(site, name)), name
    assert [w for w in ("Bottom line:", "Talk points", "mermaid") if w in page(site)] == []


def test_only_the_docs_part_has_the_read_more_links(site: Path) -> None:
    heads = {name: re.findall(r"<h2>Read more</h2>", chunk) for name, chunk in parts(site).items()}
    assert {name for name, found in heads.items() if found} == {"docs"}
    docs = part(site, "docs")
    assert all(f">{label}</h3>" in docs for name, label in PARTS if name not in ("docs", "faq", "data", "next"))


def test_the_page_has_the_progress_bar_and_the_mode_switch(site: Path) -> None:
    text = page(site)
    for piece in ('id="progress"', 'id="percent"', 'id="counter"', 'id="mode"'):
        assert piece in text
    assert 'localStorage.getItem("theme")' in text.split("</head>")[0]


def test_the_shell_commands_are_coloured(site: Path) -> None:
    text = part(site, "try")
    assert '<span class="tok-cmd">brew</span> install uv ollama gitleaks' in text
    assert '<span class="tok-string">\'eval "$(direnv hook zsh)"\'</span>' in text
    assert '<span class="tok-cmd">uv</span> run refgap check' in text
    assert "<pre><code>" not in page(site)


def test_the_page_links_the_icon_and_the_local_font(site: Path) -> None:
    text = page(site)
    assert '<link rel="icon" href="favicon.svg" type="image/svg+xml">' in text
    assert '<link rel="icon" href="favicon.ico" sizes="32x32">' in text
    assert (ROOT / "site" / "favicon.svg").is_file() and (ROOT / "site" / "favicon.ico").is_file()
    style = (ROOT / "site" / "style.css").read_text(encoding="utf-8")
    fonts = re.findall(r'url\("([^"]+)"\)', style)
    assert fonts and all((ROOT / "site" / f).is_file() for f in fonts)
    assert (ROOT / "site" / "fonts" / "OFL.txt").is_file()


def test_each_page_has_450_words_of_prose_or_less() -> None:
    for name, _ in PARTS:
        words = len(re.findall(r"[A-Za-z][\w'-]*", prose(read(f"site/pages/{name}.md"))))
        assert words <= 450, f"{name}: {words} words"


def test_each_nfr_cell_has_200_characters_or_less() -> None:
    text = read("docs/architecture.md")
    table = text[text.index("| NFR | Target and measured |") : text.index("### NFR sources")]
    cells = [row.split("|")[2].strip() for row in table.splitlines()[2:] if row.startswith("|")]
    assert len(cells) >= 9
    assert [c for c in cells if len(c) > 200] == []


def test_the_cli_reference_lists_each_option_and_each_make_target(site: Path) -> None:
    page = part(site, "docs")
    options = ("bundle", "--checklist", "--models", "--audit", "--user", "refgap-api")
    assert [o for o in options if f"<code>{o}</code>" not in page] == []
    targets = re.findall(r"^([\w-]+):.*?## ", (ROOT / "Makefile").read_text(encoding="utf-8"), re.M)
    assert [t for t in targets if f"<code>make {t}</code>" not in page] == []


def test_each_tab_answers_its_part_of_the_brief(site: Path) -> None:
    for name, words in BRIEF_WORDS.items():
        chunk = part(site, name)
        assert [w for w in words if w not in chunk] == [], name


@pytest.mark.req("B-M35")
def test_no_page_names_a_team_member(site: Path) -> None:
    for file, page in parts(site).items():
        assert [n for n in NAMES if re.search(rf"\b{n}\b", page)] == [], file


def test_each_page_links_the_author(site: Path) -> None:
    text = page(site)
    assert all(f">{name}</a>" in text for name in ("LinkedIn", "Blog", "GitHub"))
    assert 'rel="noopener"' in text


def test_no_page_loads_a_file_from_another_host(site: Path) -> None:
    text = page(site)
    assert not re.search(r'<(script|link|img)[^>]+(src|href)="(https?:)?//', text)


class _ElementText(HTMLParser):
    def __init__(self, element_id: str) -> None:
        super().__init__(convert_charrefs=True)
        self.element_id = element_id
        self.inside = False
        self.parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.inside = self.inside or dict(attrs).get("id") == self.element_id

    def handle_endtag(self, tag: str) -> None:
        self.inside = False

    def handle_data(self, data: str) -> None:
        if self.inside:
            self.parts.append(data)


def embedded_text(page: str, element_id: str) -> str:
    parser = _ElementText(element_id)
    parser.feed(page)
    return "".join(parser.parts)


def test_the_browser_reads_the_embedded_csv_unchanged(site: Path) -> None:
    page = part(site, "data")
    csv_text = all_csv(ROOT)["evals"]
    assert "<=" in csv_text
    assert embedded_text(page, "csv-evals") == csv_text
    assert (site / "data" / "evals.csv").read_text(encoding="utf-8") == csv_text


def test_the_review_holds_one_masked_note_for_each_case(site: Path) -> None:
    page = part(site, "data")
    assert len(re.findall(r'<template id="note-case-\d\d">', page)) == 32
    assert "[NAME-1]" in page
    assert embedded_text(page, "csv-review") == all_csv(ROOT)["review"]


def test_the_openapi_file_has_the_check_path_and_no_example_body(site: Path) -> None:
    schema = json.loads((site / "openapi.json").read_text(encoding="utf-8"))
    assert "/v1/check" in schema["paths"]
    assert '"examples"' not in json.dumps(schema)
    assert "<td><code>/v1/check</code></td>" in part(site, "docs")


def test_the_architecture_tab_shows_the_target_diagram(site: Path) -> None:
    page = part(site, "architecture")
    for name in ("target-architecture", "data-flow", "ai-unavailable"):
        figure = re.search(rf'<figure class="diagram" id="figure-{name}"><svg .*?</svg>', page, re.S)
        assert figure, name
        assert "<img" not in figure.group(0)
        assert all(ref.startswith(f"{name}-") for ref in re.findall(r"url\(#([\w-]+)\)", figure.group(0)))
    assert '.diagram [fill="#ffffff"] { fill: var(--surface); }' in (ROOT / "site" / "style.css").read_text(
        encoding="utf-8"
    )


def test_no_page_shows_a_comment_or_frontmatter(site: Path) -> None:
    text = page(site)
    assert "<!-- lint-style: off" not in text
    assert "timestamp:" not in text


def test_the_practices_part_has_the_dx_page_and_the_faq_is_part_7(site: Path) -> None:
    practices = part(site, "practices")
    assert "Developer experience" in practices and "blast radius" in practices
    assert 'class="qa"' not in practices
    page = part(site, "faq")
    roles = ("General practitioner", "AI engineer", "Tech lead")
    assert all(re.search(rf"<h2[^>]*>{r}", page) for r in roles)
    assert re.search(r'<p class="q"><b>Q1:</b>.*?</p><p class="a"><b>A1:</b>', page)


def test_no_part_has_a_collapsed_section(site: Path) -> None:
    assert {name: chunk.count("<details") for name, chunk in parts(site).items() if "<details" in chunk} == {}


def test_each_file_reference_links_to_the_repo_on_github(site: Path) -> None:
    for file, page in parts(site).items():
        assert '<span class="ref">' not in page, file
        for path in re.findall(r"(?<!\">)<code>([\w./-]+\.(?:md|py|yaml|json))</code>(?!</a>)", page):
            assert not (ROOT / path).is_file(), f"{file}: {path} has no link"
    assert "acme-reference-check/blob/main/docs/usage.md" in part(site, "faq")


def test_the_models_table_shows_only_the_models_that_pass(site: Path) -> None:
    page = part(site, "try")
    table, rest = page.split("Models that do not pass", 1)
    table = table[table.index("The models you can use") :]
    assert '<td class="name"><code>local/gemma4:e4b-mlx</code></td>' in table
    assert "local/qwen3.5:4b" not in table
    found = re.search(r'<table class="models">.*?</table>', rest, re.S)
    assert found
    failed = found.group(0)
    assert '<td class="name"><code>local/qwen3.5:4b</code></td><td><span class="badge FAIL">Fail</span></td>' in failed
    assert "<li>" not in failed


def test_the_eval_evidence_drops_the_cut_parts_and_marks_each_verdict(site: Path) -> None:
    text = part(site, "data")
    assert "By split" not in text and "The baseline gives no false alarm" not in text
    for title in (
        "Run facts",
        "Run 3",
        "Spread between the two runs",
        "Cut",
        "Open items",
        "Every miss",
        "Acceptance commands",
    ):
        assert not re.search(rf"<h\d[^>]*>{title}</h\d>", text), title
    assert '<td class="good">0.950 <span class="badge PASS">PASS</span></td>' in text
    assert '<td class="bad">0.900 <span class="badge FAIL">FAIL</span></td>' in text


def test_run_shows_the_server_swagger_and_curl(site: Path) -> None:
    text = part(site, "try")
    for words in ("Start the API server", "Send a referral in Swagger", "Send a referral with curl", "/health"):
        assert words in text, words
    assert '<span class="tok-cmd">curl</span>' in text


def test_next_steps_collect_each_todo_file_and_each_item(site: Path) -> None:
    from site_widgets import TODO_GROUPS, todo_rows

    folders = [folder for _, group in TODO_GROUPS for folder in group]
    tracked = subprocess.run(["git", "ls-files", "*TODO.md"], cwd=ROOT, capture_output=True, text=True, check=True)
    files = [
        str(Path(line).parent).replace(".", "") if line == "TODO.md" else str(Path(line).parent)
        for line in tracked.stdout.split()
    ]
    assert sorted(folders) == sorted(files)
    rows = {folder: todo_rows(folder) for folder in folders}
    empty = [folder for folder, found in rows.items() if not found]
    closed = [
        folder
        for folder in folders
        if "**Bottom line:** 0 open items." in (ROOT / folder / "TODO.md").read_text(encoding="utf-8")
    ]
    assert empty == closed
    text = part(site, "next")
    assert "<table>" not in text
    assert text.count('<li class="todo">') == sum(len(r) for r in rows.values())
    assert text.count('/TODO.md" target="_blank"') == sum(len(r) for r in rows.values())
    assert "Why it is open" not in text


def test_the_brief_parts_show_the_talk_minutes_of_the_brief(site: Path) -> None:
    text = page(site)
    for number, label, minutes in (
        (1, "Idea", 3),
        (2, "Run and test", 10),
        (3, "Architecture", 7),
        (4, "How I built it", 4),
        (5, "Practices", 6),
    ):
        assert f'data-part="{number}">{number} {label} · {minutes} min</a>' in text


def test_the_architecture_doc_and_the_site_show_each_diagram(site: Path) -> None:
    names = sorted(f.stem for f in (ROOT / "docs" / "diagrams").glob("*.svg"))
    doc = (ROOT / "docs" / "architecture.md").read_text(encoding="utf-8")
    assert [n for n in names if f"](diagrams/{n}.svg)" not in doc] == []
    assert [n for n in names if f'id="figure-{n}"' not in page(site)] == []
    assert "Auth middleware" in part(site, "architecture") and "<td>Circuit breaker</td>" in part(site, "architecture")


@pytest.mark.req("B-M42")
def test_each_case_shows_its_masked_bundle_with_colours(site: Path) -> None:
    page = part(site, "data")
    note = page.split('<template id="note-case-01">', 1)[1].split("</template>", 1)[0]
    assert '<code class="language-json">' in note
    assert '<span class="tok-key">"resourceType"</span>' in note
    assert "[PNR-1]" in note and "[NAME-1]" in note
    from bundle.adapter import load_bundle

    identity = load_bundle(ROOT / "data" / "synthetic" / "bundle-01.json").identity
    values = identity.names + identity.pnrs + identity.phones + identity.addresses
    assert [v for v in values if v in page] == []


def test_the_architecture_part_tells_why_each_pattern_and_how_the_sidecar_meets_the_kernel(site: Path) -> None:
    page = part(site, "architecture")
    assert "<th>Why</th>" in page and "<td>Operations layer</td>" in page
    assert ">The sidecar and the kernel</h3>" in page
    assert "kernel.Code" in page and "ADR 0013" in page
    layout = (ROOT / "docs" / "diagrams" / "module-layout.svg").read_text(encoding="utf-8")
    assert "kernel.Code" in layout
