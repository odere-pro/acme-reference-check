import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { Window } from "happy-dom";
import { describe, expect, it } from "vitest";
import BulletChart from "./BulletChart.astro";
import { fixtures } from "./BulletChart.fixtures.ts";

const container = await AstroContainer.create();
const render = async (props: Record<string, unknown>) => {
  const html = await container.renderToString(BulletChart, { props });
  const parser = new new Window().DOMParser();
  return { html, doc: parser.parseFromString(html, "text/html") };
};

describe("BulletChart", () => {
  it("R-S6 gives each row a bar and a target mark", async () => {
    const { html, doc } = await render(fixtures.default ?? {});
    expect(doc.querySelectorAll("path.target")).toHaveLength(1);
    expect(html).toContain("182.5 lines");
    expect(doc.querySelector("svg")?.getAttribute("viewBox")).toBe(
      "0 0 760 42",
    );
  });

  it("R-S6 grows by one row for each row", async () => {
    const { doc } = await render(fixtures.two ?? {});
    expect(doc.querySelectorAll("path.target")).toHaveLength(2);
    expect(doc.querySelector("svg")?.getAttribute("viewBox")).toBe(
      "0 0 760 76",
    );
  });

  it("R-S6 writes no style attribute and no inline handler", async () => {
    for (const props of Object.values(fixtures)) {
      const { html } = await render(props);
      expect(html).not.toMatch(/\sstyle=|\son[a-z]+=/);
    }
  });
});
