import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { Window } from "happy-dom";
import { describe, expect, it } from "vitest";
import Frame from "./Frame.astro";
import { fixtures } from "./Frame.fixtures.ts";

const container = await AstroContainer.create();
const render = async (
  props: Record<string, unknown>,
  slots: Record<string, string> = {},
) => {
  const html = await container.renderToString(Frame, { props, slots });
  const parser = new new Window().DOMParser();
  return { html, doc: parser.parseFromString(html, "text/html") };
};

describe("Frame", () => {
  it("R-S6 puts the 3 slots in the left column, the main column and the right column", async () => {
    const { doc } = await render(fixtures.default ?? {}, {
      left: "<p>Left</p>",
      default: "<p>Main</p>",
      right: "<p>Right</p>",
    });
    expect(doc.querySelector("aside.side")?.textContent).toBe("Left");
    expect(doc.querySelector("main")?.textContent).toBe("Main");
    expect(doc.querySelector("aside.outline")?.textContent).toBe("Right");
    expect(doc.querySelector("aside.side")?.getAttribute("aria-label")).toBe(
      "Site",
    );
  });

  it("R-S6 writes no style attribute and no inline handler", async () => {
    for (const props of Object.values(fixtures)) {
      const { html } = await render(props, { default: "<p>Text</p>" });
      expect(html).not.toMatch(/\sstyle=|\son[a-z]+=/);
    }
  });
});
