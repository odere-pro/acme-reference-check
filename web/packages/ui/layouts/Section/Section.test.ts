import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { Window } from "happy-dom";
import { describe, expect, it } from "vitest";
import Section from "./Section.astro";
import { fixtures } from "./Section.fixtures.ts";

const container = await AstroContainer.create();
const render = async (
  props: Record<string, unknown>,
  slots: Record<string, string> = {},
) => {
  const html = await container.renderToString(Section, { props, slots });
  const parser = new new Window().DOMParser();
  return { html, doc: parser.parseFromString(html, "text/html") };
};

describe("Section", () => {
  it("R-S6 writes a section with its ID, a heading and the slot", async () => {
    const { doc } = await render(fixtures.default ?? {}, {
      default: "<p>Body</p>",
    });
    const section = doc.querySelector("section[data-section]");
    expect(section?.id).toBe("setup");
    expect(section?.querySelector("h2")?.textContent).toBe("Set up");
    expect(section?.textContent).toContain("Body");
  });

  it("R-S6 writes no style attribute and no inline handler", async () => {
    for (const props of Object.values(fixtures)) {
      const { html } = await render(props, { default: "<p>Text</p>" });
      expect(html).not.toMatch(/\sstyle=|\son[a-z]+=/);
    }
  });
});
