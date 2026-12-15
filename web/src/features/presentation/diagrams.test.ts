import { describe, expect, it } from "vitest";
import { GET, getStaticPaths } from "../../pages/diagrams/[name].svg";

describe("diagram files", () => {
  it("R-S4 serves each repo diagram as an SVG file of the site", async () => {
    const names = getStaticPaths().map((path) => path.params.name);
    expect(names).toContain("data-flow");
    const context = { params: { name: "data-flow" } } as unknown as Parameters<
      typeof GET
    >[0];
    const response = await GET(context);
    expect(response.headers.get("Content-Type")).toBe("image/svg+xml");
    expect(await response.text()).toMatch(/^<svg /);
  });
});
