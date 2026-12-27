import type { ElementContent, Properties, Root } from "hast";
import { describe, expect, it } from "vitest";
import { attrsOf, toNodes, widgetsIn } from "./nodes";
import { html } from "./test-html";

const text = (value: string): ElementContent => ({ type: "text", value });
const el = (
  tagName: string,
  ...children: ElementContent[]
): ElementContent => ({ type: "element", tagName, properties: {}, children });
const ODD = {
  className: ["badge", "PASS"],
  htmlFor: "x",
  start: 3,
  disabled: true,
  hidden: false,
  colSpan: 2,
  title: null,
};

describe("plain nodes", () => {
  it("R-S4 keeps the attributes of an element as HTML names", () => {
    expect(attrsOf(ODD as unknown as Properties)).toEqual({
      class: "badge PASS",
      for: "x",
      start: "3",
      disabled: true,
      colspan: "2",
    });
  });

  it("R-S4 turns a paragraph that is only a widget line into a widget node", () => {
    const root: Root = {
      type: "root",
      children: [
        el("p", text("{{diagram: data-flow }}")),
        el("p", text("{{tiles}}")),
        el("p", text("Text {{tiles}}")),
        el("p", text("{{a}}"), text("b")),
        { type: "comment", value: "c" },
        el("ul", el("li", el("p", text("{{pulls}}")))),
      ],
    };
    const nodes = toNodes(root);
    expect(widgetsIn(nodes)).toEqual([
      { name: "diagram", arg: "data-flow" },
      { name: "tiles", arg: "" },
      { name: "pulls", arg: "" },
    ]);
    expect(html(nodes)).toBe(
      "{{diagram: data-flow}}{{tiles}}<p>Text {{tiles}}</p><p>{{a}}b</p><ul><li>{{pulls}}</li></ul>",
    );
  });

  it("R-S4 keeps a short ID and a short file name on one line, but not in code", () => {
    const name = "a-long-name-of-a-guide-to-models.md";
    const root: Root = {
      type: "root",
      children: [
        el("p", text("(R-M10, see guide-models.md) and rules-only")),
        el("p", text(name), el("code", text("R-M10"))),
      ],
    };
    expect(html(toNodes(root))).toBe(
      `<p>(<span class="nowrap">R-M10</span>, see <span class="nowrap">guide-models.md</span>) and rules-only</p><p>${name}<code>R-M10</code></p>`,
    );
  });

  it("R-S4 keeps a short table cell on one line and marks a long one", () => {
    const long = "a cell with more text than the limit of one line";
    const root: Root = {
      type: "root",
      children: [
        el("td", el("code", text("refgap check"))),
        el("td", text(long)),
        el("td"),
      ],
    };
    expect(html(toNodes(root))).toBe(
      `<td class="nowrap"><code>refgap check</code></td><td class="long">${long}</td><td></td>`,
    );
  });

  it("R-S4 drops inline style and event attributes, and maps data and aria names", () => {
    const props = {
      style: "color: red",
      onClick: "x()",
      dataFootnoteRef: true,
      ariaDescribedBy: "n1",
      href: "#a",
    };
    expect(attrsOf(props as unknown as Properties)).toEqual({
      "data-footnote-ref": true,
      "aria-describedby": "n1",
      href: "#a",
    });
  });

  it("R-S4 stops on a script element in the tree", () => {
    const root: Root = { type: "root", children: [el("script", text("x"))] };
    expect(() => toNodes(root)).toThrow(
      "the Markdown holds an element that the site does not allow: script",
    );
  });

  it("R-S4 stops on a widget line that does not parse", () => {
    for (const line of ["{{diagram:data-flow}}", "{{Bad name}}"]) {
      const root: Root = { type: "root", children: [el("p", text(line))] };
      expect(() => toNodes(root)).toThrow("the widget line does not parse");
    }
  });

  it("R-S4 stops on a link or an image with an unsafe scheme", () => {
    expect(() => attrsOf({ href: "javascript:alert(1)" })).toThrow(
      "the Markdown holds an unsafe href",
    );
    expect(() => attrsOf({ src: " data:image/png,x" })).toThrow(
      "the Markdown holds an unsafe src",
    );
    expect(attrsOf({ href: "https://x.test/" })).toEqual({
      href: "https://x.test/",
    });
  });
});
