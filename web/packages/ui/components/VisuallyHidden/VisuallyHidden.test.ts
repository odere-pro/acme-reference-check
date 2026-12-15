import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { Window } from "happy-dom";
import { describe, expect, it } from "vitest";
import VisuallyHidden from "./VisuallyHidden.astro";
import { fixtures } from "./VisuallyHidden.fixtures.ts";

const container = await AstroContainer.create();
const render = async (props: Record<string, unknown>) => {
  const html = await container.renderToString(VisuallyHidden, { props });
  const parser = new new Window().DOMParser();
  return { html, doc: parser.parseFromString(html, "text/html") };
};

describe("VisuallyHidden", () => {
  it("R-S6 keeps the text for a screen reader and hides it from view", async () => {
    const { doc } = await render(fixtures.default ?? {});
    const node = doc.querySelector(".visually-hidden");
    expect(node?.tagName).toBe("SPAN");
    expect(node?.textContent).toBe("Opens in a new tab");
  });

  it("R-S6 writes no style attribute and no inline handler", async () => {
    for (const props of Object.values(fixtures)) {
      const { html } = await render(props);
      expect(html).not.toMatch(/\sstyle=|\son[a-z]+=/);
    }
  });
});
