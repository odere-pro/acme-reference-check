import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { Window } from "happy-dom";
import { describe, expect, it } from "vitest";
import Figure from "./Figure.astro";
import { fixtures } from "./Figure.fixtures.ts";

const container = await AstroContainer.create();
const render = async (props: Record<string, unknown>) => {
  const html = await container.renderToString(Figure, { props });
  const parser = new new Window().DOMParser();
  return { html, doc: parser.parseFromString(html, "text/html") };
};

describe("Figure", () => {
  it("R-S6 shows an image with its text and a caption", async () => {
    const { doc } = await render(fixtures.image ?? {});
    const img = doc.querySelector("figure img");
    expect(img?.getAttribute("src")).toBe(fixtures.image?.src);
    expect(img?.getAttribute("alt")).toBe("The flow of one request");
    expect(doc.querySelector("figcaption")?.textContent).toBe(
      "Figure 1: the flow.",
    );
  });

  it("R-S6 writes no caption when none is given", async () => {
    const { doc } = await render(fixtures.plain ?? {});
    expect(doc.querySelector("figcaption")).toBeNull();
  });

  it("R-S6 writes no style attribute and no inline handler", async () => {
    for (const props of Object.values(fixtures)) {
      const { html } = await render(props);
      expect(html).not.toMatch(/\sstyle=|\son[a-z]+=/);
    }
  });
});
