import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { Window } from "happy-dom";
import { describe, expect, it } from "vitest";
import StatTiles from "./StatTiles.astro";
import { fixtures } from "./StatTiles.fixtures.ts";

const container = await AstroContainer.create();
const render = async (props: Record<string, unknown>) => {
  const html = await container.renderToString(StatTiles, { props });
  const parser = new new Window().DOMParser();
  return { html, doc: parser.parseFromString(html, "text/html") };
};

describe("StatTiles", () => {
  it("R-S6 shows the value next to the base text and the goal", async () => {
    const { doc } = await render(fixtures.default ?? {});
    const tile = doc.querySelector(".tile");
    expect(doc.querySelectorAll(".tile")).toHaveLength(2);
    expect(tile?.querySelector(".value")?.textContent).toBe("95%");
    expect(tile?.querySelector(".base")?.textContent).toContain("Before: 0%");
    expect(tile?.querySelector(".base")?.textContent).toContain(
      "Goal: 95% or more",
    );
  });

  it("R-S6 writes no style attribute and no inline handler", async () => {
    for (const props of Object.values(fixtures)) {
      const { html } = await render(props);
      expect(html).not.toMatch(/\sstyle=|\son[a-z]+=/);
    }
  });
});
