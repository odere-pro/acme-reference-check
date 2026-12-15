from __future__ import annotations

import argparse
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

POLICY = (
    "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; "
    "connect-src 'self'; base-uri 'none'; form-action 'none'; object-src 'none'; require-trusted-types-for 'script'"
)
DIST = "web/dist"
URL_ATTRS = (
    "src",
    "href",
    "srcset",
    "imagesrcset",
    "poster",
    "action",
    "data",
    "xlink:href",
    "formaction",
    "ping",
    "background",
    "to",
    "from",
    "values",
)
LISTS = {"srcset": ",", "imagesrcset": ",", "values": ";"}
IMAGE_URLS = ("src", "srcset")
SCHEME = re.compile(r"^([a-z][a-z0-9+.-]*):")


class Page(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.count = 0
        self.charset_at = -2
        self.in_head = False
        self.policies: list[tuple[int, str, bool]] = []
        self.problems: list[str] = []
        self.script: tuple[bool, list[str]] | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {name: value or "" for name, value in attrs}
        names = [name for name, _ in attrs]
        self.problems.extend(
            f"repeated {name} attribute on <{tag}>" for name in sorted(set(names)) if names.count(name) > 1
        )
        self.in_head = self.in_head or tag == "head"
        if tag == "meta" and values.get("http-equiv", "").lower() == "refresh":
            self.problems.append("meta refresh")
        if tag == "meta" and "charset" in values:
            self.charset_at = self.count
        if tag == "meta" and values.get("http-equiv", "").lower() == "content-security-policy":
            self.policies.append((self.count, values.get("content", ""), self.in_head))
        self.count += 1
        if tag == "style":
            self.problems.append("inline <style>")
        if tag == "script":
            self.script = ("src" in values, [])
        self.problems.extend(attr_problems(tag, values))

    def handle_data(self, data: str) -> None:
        if self.script is not None:
            self.script[1].append(data)

    def handle_endtag(self, tag: str) -> None:
        self.in_head = self.in_head and tag != "head"
        if tag == "script" and self.script is not None:
            has_src, text = self.script
            if not has_src or "".join(text).strip():
                self.problems.append("inline <script>")
            self.script = None


def urls(name: str, value: str) -> list[str]:
    clean = re.sub(r"[\t\n\r]", "", value).strip().lower().replace("\\", "/")
    if name not in LISTS:
        return [clean]
    return [part.split()[0] for part in clean.split(LISTS[name]) if part.strip()]


def other_host(tag: str, name: str, url: str) -> bool:
    scheme = SCHEME.match(url)
    image = tag == "img" and name in IMAGE_URLS
    return url.startswith("//") or bool(scheme and (scheme.group(1) != "data" or not image))


def attr_problems(tag: str, values: dict[str, str]) -> list[str]:
    out: list[str] = []
    for name, value in values.items():
        found = urls(name, value) if name in URL_ATTRS else []
        if name == "style":
            out.append(f"style attribute on <{tag}>")
        elif name.startswith("on"):
            out.append(f"{name} handler on <{tag}>")
        elif name == "srcdoc":
            out.append(f"srcdoc attribute on <{tag}>")
        elif any(url.startswith("javascript:") for url in found):
            out.append(f"javascript: URL on <{tag}>")
        elif (tag, name) != ("a", "href") and any(other_host(tag, name, url) for url in found):
            out.append(f"{name} to another host on <{tag}>")
    return out


def csp_problems(page: Page) -> list[str]:
    if not page.policies:
        return ["no CSP meta tag"]
    if len(page.policies) > 1:
        return [f"{len(page.policies)} CSP meta tags"]
    at, content, in_head = page.policies[0]
    if not in_head:
        return ["the CSP meta tag is not in <head>"]
    if content != POLICY:
        return ["the CSP meta tag differs from the policy of ADR 0025"]
    if at != page.charset_at + 1:
        return ["the CSP meta tag is not the first element after the charset"]
    return []


def page_problems(text: str) -> list[str]:
    page = Page()
    page.feed(text)
    page.close()
    return csp_problems(page) + page.problems


def pages(root: Path) -> list[Path]:
    return sorted((root / DIST).rglob("*.html"))


def scan(root: Path) -> list[str]:
    return [
        f"{path.relative_to(root).as_posix()}: {problem}"
        for path in pages(root)
        for problem in page_problems(path.read_text(encoding="utf-8"))
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check the CSP meta tag and the inline code of each built page.")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args(argv)
    root = args.root.resolve()
    found = pages(root)
    if not found:
        print(f"{DIST}: no HTML page. Run make web-build first")
        return 2
    problems = scan(root)
    for line in problems:
        print(line)
    print(f"csp-check: {len(found)} pages, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
