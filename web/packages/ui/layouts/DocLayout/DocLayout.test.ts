import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { Window } from "happy-dom";
import { describe, expect, it } from "vitest";
import DocLayout from "./DocLayout.astro";
import { fixtures } from "./DocLayout.fixtures.ts";

const container = await AstroContainer.create();
const render = async (
  props: Record<string, unknown>,
  slots: Record<string, string> = {},
) => {
  const html = await container.renderToString(DocLayout, { props, slots });
  const parser = new new Window().DOMParser();
  return { html, doc: parser.parseFromString(html, "text/html") };
};

describe("DocLayout", () => {
  it("R-S6 puts one document in the main column, with the navigation on the left", async () => {
    const { doc } = await render(fixtures.default ?? {}, {
      default: "<p>Body</p>",
      left: "<p>Docs</p>",
    });
    expect(doc.querySelector("main article h1")?.textContent).toBe(
      "A document",
    );
    expect(doc.querySelector("main article")?.textContent).toContain("Body");
    expect(doc.querySelector("aside.side")?.textContent).toBe("Docs");
  });

  it("R-S6 writes no style attribute and no inline handler", async () => {
    for (const props of Object.values(fixtures)) {
      const { html } = await render(props, { default: "<p>Text</p>" });
      expect(html).not.toMatch(/\sstyle=|\son[a-z]+=/);
    }
  });
});
