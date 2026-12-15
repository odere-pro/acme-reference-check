import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { describe, expect, it, vi } from "vitest";
import Tiles from "./Tiles.astro";

vi.mock(
  "../../data",
  async () => import("../../data/tests/fixtures/site-data.fixtures"),
);

describe("Tiles.astro", () => {
  it("R-S4 shows each key metric as a tile and links the CSV", async () => {
    const container = await AstroContainer.create();
    const html = await container.renderToString(Tiles);
    expect(html).toContain("Missing information found");
    expect(html).toContain("98%");
    expect(html).toContain("39 of 40 missing elements, over the 5 runs");
    expect(html).toContain("Rules alone: 100% · Goal: 20% or less");
    expect(html).toMatch(/href="\/[^"]*data\/key\.csv" download/);
  });
});
