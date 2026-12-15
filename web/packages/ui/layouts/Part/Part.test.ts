import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { Window } from "happy-dom";
import { describe, expect, it } from "vitest";
import Part from "./Part.astro";
import { fixtures } from "./Part.fixtures.ts";

const container = await AstroContainer.create();
const render = async (
  props: Record<string, unknown>,
  slots: Record<string, string> = {},
) => {
  const html = await container.renderToString(Part, { props, slots });
  const parser = new new Window().DOMParser();
  return { html, doc: parser.parseFromString(html, "text/html") };
};

describe("Part", () => {
  it("R-S6 writes the kicker, the heading, the lead and the part number", async () => {
    const { doc } = await render(fixtures.default ?? {}, {
      default: "<p>Body</p>",
    });
    const part = doc.querySelector("section.part");
    expect(part?.id).toBe("overview");
    expect(part?.getAttribute("data-part")).toBe("1");
    expect(doc.querySelector(".kicker")?.textContent).toBe("Part 1");
    expect(doc.querySelector("h1")?.textContent).toBe("Overview");
    expect(doc.querySelector(".lead")?.textContent).toBe(
      "What the part shows.",
    );
    expect(part?.textContent).toContain("Body");
  });

  it("R-S6 writes no style attribute and no inline handler", async () => {
    for (const props of Object.values(fixtures)) {
      const { html } = await render(props, { default: "<p>Text</p>" });
      expect(html).not.toMatch(/\sstyle=|\son[a-z]+=/);
    }
  });
});
