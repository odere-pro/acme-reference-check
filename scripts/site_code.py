from __future__ import annotations

import html
import re

BLOCK = re.compile(r'<pre><code class="language-(?:bash|sh|shell)">(.*?)</code></pre>', re.DOTALL)
TOKEN = re.compile(
    r"(?P<comment>(?<!\S)#.*$)"
    r"|(?P<string>\"(?:[^\"\\]|\\.)*\"|'[^']*')"
    r"|(?P<var>\$\(|\$\{?\w+\}?)"
    r"|(?P<flag>(?<![\w-])--?[A-Za-z][\w-]*)"
    r"|(?P<op>&&|\|\||[|;])"
    r"|(?P<word>[^\s\"'|;&$]+)",
    re.M,
)
KINDS = ("comment", "string", "var", "flag", "op")
JSON_TOKEN = re.compile(
    r'(?P<key>"(?:[^"\\]|\\.)*"(?=\s*:))'
    r'|(?P<string>"(?:[^"\\]|\\.)*")'
    r"|(?P<num>-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)"
    r"|(?P<lit>\b(?:true|false|null)\b)"
)


def span(kind: str, text: str) -> str:
    return f'<span class="tok-{kind}">{html.escape(text, quote=False)}</span>'


def colour_line(line: str) -> str:
    out, at, command = [], 0, True
    for found in TOKEN.finditer(line):
        out.append(html.escape(line[at : found.start()], quote=False))
        kind = found.lastgroup or "word"
        text = found.group(0)
        if kind in KINDS:
            out.append(span(kind, text))
            command = kind == "op"
        elif command:
            out.append(span("cmd", text))
            command = False
        else:
            out.append(html.escape(text, quote=False))
        at = found.end()
    out.append(html.escape(line[at:], quote=False))
    return "".join(out)


def colour_shell(rendered: str) -> str:
    def block(match: re.Match[str]) -> str:
        source = html.unescape(match.group(1))
        lines = "\n".join(colour_line(line) for line in source.split("\n"))
        return f'<pre><code class="language-bash">{lines}</code></pre>'

    return BLOCK.sub(block, rendered)


def colour_json(text: str) -> str:
    out, at = [], 0
    for found in JSON_TOKEN.finditer(text):
        out.append(html.escape(text[at : found.start()], quote=False))
        out.append(span(found.lastgroup or "string", found.group(0)))
        at = found.end()
    out.append(html.escape(text[at:], quote=False))
    return "".join(out)
