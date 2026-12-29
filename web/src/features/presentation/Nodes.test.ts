import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { describe, expect, it, vi } from "vitest";
import type { UiNode } from "../../lib/nodes";
import Nodes from "./Nodes.astro";

vi.mock("./components", () => ({ widgetComponents: {} }));

const text = (value: string): UiNode => ({ type: "text", value });
const el = (
  tag: string,
  attrs: Record<string, string | true>,
  ...children: UiNode[]
): UiNode => ({ type: "element", tag, attrs, children });

async function render(nodes: UiNode[]): Promise<string> {
  const container = await AstroContainer.create();
  return container.renderToString(Nodes, { props: { nodes } });
}

describe("Nodes.astro", () => {
  it("R-S4 renders void elements with no end tag", async () => {
    const html = await render([
      el("p", {}, text("a"), el("br", {}), text("b")),
      el("hr", {}),
      el("img", { src: "a.svg", alt: "A" }),
      el("input", { type: "checkbox", checked: true, disabled: true }),
    ]);
    expect(html).toContain('<p>a<br/>b</p><hr/><img src="a.svg" alt="A"/>');
    expect(html).toContain('<input type="checkbox" checked disabled/>');
    expect(html).not.toMatch(/<\/(br|hr|img|input)>|style=|<script/);
  });

  it("R-S4 gives each code block a Copy button", async () => {
    const block = (code: string): UiNode =>
      el("pre", {}, el("code", { class: "language-bash" }, text(code)));
    const html = await render([
      block("make api\n"),
      el("ol", {}, el("li", {}, block("make check\n"))),
    ]);
    expect(html.match(/data-ui-copy(?=[ =>])/g)).toHaveLength(2);
    expect(html.match(/data-label="Copy"/g)).toHaveLength(2);
    expect(html).toMatch(/ui-visually-hidden[^>]*>\s*make api\s*</);
    expect(html).toMatch(/ui-visually-hidden[^>]*>\s*make check\s*</);
    expect(html).toContain(
      '<span data-part="language">shell</span><pre><code class="language-bash">make api\n</code></pre>',
    );
    expect(
      await render([el("pre", {}, el("code", {}, text("x")))]),
    ).not.toContain('data-part="language"');
  });

  it("R-S4 makes a command in a sentence a button that copies it", async () => {
    const code = (value: string): UiNode => el("code", {}, text(value));
    const html = await render([
      el(
        "p",
        {},
        text("Run "),
        code("make eval"),
        text(" with "),
        code("make"),
      ),
      el("p", {}, code("xcode-select --install"), code("eval/cases.yaml")),
    ]);
    expect(html.match(/data-copy-inline/g)).toHaveLength(2);
    expect(html).toMatch(
      /<button type="button" class="copy-inline" data-copy-inline aria-label="Copy make eval">\s*<code>make eval<\/code>\s*<\/button>/,
    );
    expect(html).toContain('aria-label="Copy xcode-select --install"');
    expect(html).toContain("<code>make</code>");
    expect(html).toContain("<code>eval/cases.yaml</code>");
    const linked = await render([
      el("p", {}, el("a", { href: "#x" }, el("em", {}, code("make eval")))),
    ]);
    expect(linked).not.toContain("data-copy-inline");
  });

  it("R-S4 gives a table cell that holds only a command a Copy button", async () => {
    const cell = (...children: UiNode[]): UiNode =>
      el("td", { class: "nowrap" }, ...children);
    const code = (value: string): UiNode => el("code", {}, text(value));
    const html = await render([
      el(
        "table",
        {},
        el(
          "tr",
          {},
          cell(code("make check")),
          cell(code("models.yaml")),
          cell(text("Run "), code("make eval")),
        ),
      ),
    ]);
    expect(html.match(/data-ui-copy(?=[ =>])/g)).toHaveLength(1);
    expect(html).toContain("<pre><code>make check</code></pre>");
    expect(html).not.toMatch(/class="[^"]*" class=/);
    expect(html.match(/<td class="nowrap"/g)).toHaveLength(3);
    expect(html).toContain(
      '<td class="nowrap" data-short><code>models.yaml</code></td>',
    );
    expect(html).toContain('Run <button type="button" class="copy-inline"');
  });

  it("R-S4 shows a warning as a callout and a key as a key", async () => {
    const html = await render([
      el(
        "blockquote",
        {},
        el("p", {}, el("strong", {}, text("Warning:")), text(" Do not.")),
      ),
      el("p", {}, el("code", {}, text("Ctrl + C"))),
    ]);
    expect(html).toContain('role="note"');
    expect(html).not.toContain("<blockquote");
    expect(html).toContain("<kbd>Ctrl + C</kbd>");
  });

  it("R-S4 escapes the text of a node", async () => {
    expect(
      await render([el("p", {}, text("<script>x</script> & y"))]),
    ).toContain("<p>&lt;script&gt;x&lt;/script&gt; &amp; y</p>");
  });

  it("R-S4 stops the build on a widget with no component", async () => {
    await expect(
      render([{ type: "widget", name: "tiles", arg: "" }]),
    ).rejects.toThrow("the widget {{tiles}} has no component yet");
  });
});
