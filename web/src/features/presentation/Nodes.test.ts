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
  it("R-S4 renders void elements with no end tag, and a code block that the keyboard can scroll", async () => {
    const html = await render([
      el("p", {}, text("a"), el("br", {}), text("b")),
      el("hr", {}),
      el("img", { src: "a.svg", alt: "A" }),
      el("input", { type: "checkbox", checked: true, disabled: true }),
      el(
        "pre",
        {},
        el("code", { class: "language-bash" }, text("make check\n")),
      ),
    ]);
    expect(html).toContain('<p>a<br/>b</p><hr/><img src="a.svg" alt="A"/>');
    expect(html).toContain('<input type="checkbox" checked disabled/>');
    expect(html).toContain(
      '<pre tabindex="0"><code class="language-bash">make check\n</code></pre>',
    );
    expect(html).not.toMatch(/<\/(br|hr|img|input)>|style=|<script/);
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
