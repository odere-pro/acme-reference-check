import pytest
from site_code import colour_json, colour_line, colour_shell

pytestmark = pytest.mark.req("B-M40")


def test_each_part_of_a_shell_line_gets_its_colour() -> None:
    line = colour_line('export KEY="$(openssl rand)" && make check --fast $HOME # note')
    assert line.startswith('<span class="tok-cmd">export</span> KEY=')
    assert '<span class="tok-string">"$(openssl rand)"</span>' in line
    assert '<span class="tok-op">&amp;&amp;</span> <span class="tok-cmd">make</span> check' in line
    assert '<span class="tok-flag">--fast</span>' in line
    assert '<span class="tok-var">$HOME</span>' in line
    assert '<span class="tok-comment"># note</span>' in line


def test_only_shell_blocks_are_coloured() -> None:
    shell = '<pre><code class="language-bash">git clone &lt;repo URL&gt; repo\n</code></pre>'
    other = '<pre><code class="language-json">{"a": 1}</code></pre>'
    out = colour_shell(shell + other)
    assert '<span class="tok-cmd">git</span> clone &lt;repo URL&gt; repo' in out
    assert other in out


@pytest.mark.req("B-M42")
def test_each_part_of_a_json_text_gets_its_colour() -> None:
    out = colour_json('{"a": "x<y", "n": -1.5, "ok": true, "none": null, "list": ["b"]}')
    assert out.startswith('{<span class="tok-key">"a"</span>: <span class="tok-string">"x&lt;y"</span>')
    assert '<span class="tok-num">-1.5</span>' in out
    assert '<span class="tok-lit">true</span>' in out and '<span class="tok-lit">null</span>' in out
    assert '[<span class="tok-string">"b"</span>]' in out
