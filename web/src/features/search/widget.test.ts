import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { describe, expect, it, vi } from "vitest";
import Search from "./Search.astro";

vi.mock(
  "../../data",
  async () => import("../../data/tests/fixtures/site-data.fixtures"),
);

describe("search widget", () => {
  it("R-S4 shows the search dialog with the filters and a link for each result", async () => {
    const container = await AstroContainer.create();
    const html = await container.renderToString(Search, {
      props: { parts: [] },
    });
    expect(html).toContain("data-ui-search-dialog");
    expect(html).toMatch(/data-shortcut="k"/);
    expect(html.match(/role="option"[^>]*>\s*<svg/g)?.length).toBe(
      html.match(/role="option"/g)?.length,
    );
    expect(html.match(/role="option"/g)?.length).toBeGreaterThan(2);
    expect(html).toMatch(/href="#q1"[^>]*data-filter="question"/);
    expect(html).toMatch(/href="#case-01"[^>]*data-filter="case"/);
    for (const label of [
      "All",
      "Sections",
      "Make targets",
      "Questions",
      "Cases",
    ])
      expect(html).toContain(`>${label}<`);
  });
});
