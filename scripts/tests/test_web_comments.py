from pathlib import Path

import pytest
import web_comments

pytestmark = pytest.mark.req("R-S4")

GOOD_TS = """const OUTSIDE = /^([a-z][a-z0-9+.-]*:|#)/i;
const url = "https://example.org/a";
const glob = '/* not a comment */';
const half = total / 2 / count;
const tail = path.replace(/\\/+$/, "");
const tpl = `a // b ${url}`;
const cls = /[/*]/;
function f() {
  return /[/*]/.test(typeof /a\\//);
}
"""

GOOD_ASTRO = """---
const href = "https://example.org/";
---

<a href={href}>https://example.org/ and a // b</a>
<ul>{items.map((item) => { return <li>{item ? "a//b" : '/*'}</li>; })}</ul>
<script>
  const x = "//";
</script>
<style>
  a { background: url(//example.org/x.png); }
</style>
"""


def put(root: Path, rel: str, text: str) -> Path:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def test_good_code_has_no_comment() -> None:
    assert web_comments.comment_lines(GOOD_TS, ".ts") == []
    assert web_comments.comment_lines(GOOD_ASTRO, ".astro") == []
    assert web_comments.comment_lines("a { content: '/*'; }\n", ".css") == []


@pytest.mark.parametrize(
    ("text", "suffix", "lines"),
    [
        ("const a = 1;\n// note\n", ".ts", [2]),
        ("const a = 1; /* note */\n", ".mjs", [1]),
        ("const a = 1;\n\n/**\n * doc\n */\nexport {};\n", ".ts", [3]),
        ("a {\n  color: red; /* note */\n}\n", ".css", [2]),
        ("---\nconst a = 1; // note\n---\n<p>{a}</p>\n", ".astro", [2]),
        ("---\n---\n<p>x</p>\n<!-- note -->\n", ".astro", [4]),
        ("<p>x</p>\n{/* note */}\n", ".astro", [2]),
        ("<p>x</p>\n{a /* note */}\n", ".astro", [2]),
        ("<ul>\n{xs.map((x) => {\n  return x; // note\n})}\n</ul>\n", ".astro", [3]),
        ("<p>x</p>\n<script>\n  // note\n</script>\n", ".astro", [3]),
        ("<p>x</p>\n<style is:global>\n  a { color: red; }\n  /* note */\n</style>\n", ".astro", [4]),
        ("const a = 'x';\n// one\n// two\n", ".js", [2, 3]),
        ("---\r\nconst a = 1; // note\r\n---\r\n<p>{a}</p>\r\n", ".astro", [2]),
        ("export const a = 1;\n// note\n", ".tsx", [2]),
        ("module.exports = 1;\n/* note */\n", ".cjs", [2]),
    ],
)
def test_comment_is_found(text: str, suffix: str, lines: list[int]) -> None:
    assert web_comments.comment_lines(text, suffix) == lines


def test_unclosed_string_and_regex_stop_at_the_line_end() -> None:
    assert web_comments.comment_lines("const a = 'x\n// note\n", ".ts") == [2]
    assert web_comments.comment_lines("const a = (/x\n// note\n", ".ts") == [2]
    assert web_comments.comment_lines("const a = 'x\\'y';\n", ".ts") == []
    assert web_comments.comment_lines("const a = /\\//;\n", ".ts") == []
    assert web_comments.comment_lines("const a = `x", ".ts") == []
    assert web_comments.comment_lines("/* open", ".css") == [1]


def test_scan_walks_web_and_skips_built_folders(tmp_path: Path) -> None:
    put(tmp_path, "web/src/a.ts", "export {};\n// note\n")
    put(tmp_path, "web/src/b.ts", "export {};\n")
    put(tmp_path, "web/src/c.json", "{}\n")
    put(tmp_path, "web/README.md", "// not code\n")
    for folder in ("node_modules/x", "dist", ".astro", "coverage"):
        put(tmp_path, f"web/{folder}/d.js", "// note\n")
    assert web_comments.scan(tmp_path) == ["web/src/a.ts:2: comment in web code"]


def test_main_exit_codes(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    put(tmp_path, "web/src/a.ts", "export {};\n")
    assert web_comments.main(["--root", str(tmp_path)]) == 0
    put(tmp_path, "web/src/b.css", "/* x */\n")
    assert web_comments.main(["--root", str(tmp_path)]) == 1
    assert capsys.readouterr().out == "web/src/b.css:1: comment in web code\n"
