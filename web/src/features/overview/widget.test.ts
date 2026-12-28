import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { describe, expect, it, vi } from "vitest";
import Start from "./Start.astro";
import Tiles from "./Tiles.astro";

vi.mock(
  "../../data",
  async () => import("../../data/tests/fixtures/site-data.fixtures"),
);

describe("Tiles.astro", () => {
  it("R-S4 shows each key metric as a tile and links no CSV file", async () => {
    const container = await AstroContainer.create();
    const html = await container.renderToString(Tiles);
    expect(html).toContain("Missing information found");
    expect(html).toContain("98%");
    expect(html).toContain("39 of 40 missing elements, over the 5 runs");
    expect(html).toContain("Rules alone: 100% · Goal: 20% or less");
    expect(html).toContain("Goal met");
    expect(html).not.toContain(".csv");
  });

  it("R-S4 shows one start card for each role with links into the page", async () => {
    const container = await AstroContainer.create();
    const html = await container.renderToString(Start);
    expect(html.match(/<article/g)).toHaveLength(3);
    for (const role of ["General practitioner", "AI engineer", "Tech lead"])
      expect(html).toContain(role);
    expect(html).toContain('href="#the-key-decision"');
  });
});
