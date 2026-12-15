import { describe, expect, it } from "vitest";
import { markdownRenderer } from "./markdown";
import { widgetsIn } from "./nodes";
import { markWidgets, partText, renderPart } from "./segments";
import { html } from "./test-html";

const SOURCE = `---
description: "d"
---
<!-- a note -->
# The title

One lead
sentence.

## A section

Text.
{{tiles}}
1. Step one.

   {{pulls}}

2. Step two.

{{diagram: data-flow}}
`;

describe("part segments", () => {
  it("R-S4 reads the title and the lead without the frontmatter and comments", () => {
    const part = partText(SOURCE);
    expect(part.title).toBe("The title");
    expect(part.lead).toBe("One lead sentence.");
    expect(part.body.startsWith("## A section")).toBe(true);
  });

  it("R-S4 stops when a page has no title", () => {
    expect(() => partText("No title\n")).toThrow(
      "the page has no title and lead",
    );
  });

  it("R-S4 leaves a widget line in a code block as it is", () => {
    const code = "```\n{{tiles}}\n```\n{{faq}}";
    expect(markWidgets(code)).toBe("```\n{{tiles}}\n```\n\n{{faq}}\n");
  });

  it("R-S4 keeps a code block open until its own fence closes it", () => {
    const code = "~~~\n```\n{{tiles}}\n~~~\n{{faq}}";
    expect(markWidgets(code)).toBe("~~~\n```\n{{tiles}}\n~~~\n\n{{faq}}\n");
  });

  it("R-S4 puts each widget line in its own paragraph", () => {
    expect(markWidgets("Text.\n{{tiles}}\nMore.")).toBe(
      "Text.\n\n{{tiles}}\n\nMore.",
    );
  });

  it("R-S4 renders a part, and a widget stays in its list item", async () => {
    const render = markdownRenderer({
      repo: "https://github.com/o/r",
      branch: "main",
      kindOf: () => null,
    });
    const part = await renderPart(SOURCE, (markdown) => render(markdown, "."));
    expect(widgetsIn(part.nodes)).toEqual([
      { name: "tiles", arg: "" },
      { name: "pulls", arg: "" },
      { name: "diagram", arg: "data-flow" },
    ]);
    expect(html(part.nodes)).toContain(
      "<li>\n<p>Step one.</p>\n{{pulls}}\n</li>",
    );
    expect(html(part.nodes)).toContain('<h2 id="a-section">A section</h2>');
  });
});
