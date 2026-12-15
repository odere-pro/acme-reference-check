import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { Window } from "happy-dom";
import { describe, expect, it } from "vitest";
import BarChart from "./BarChart.astro";
import { fixtures } from "./BarChart.fixtures.ts";

const container = await AstroContainer.create();
const render = async (props: Record<string, unknown>) => {
  const html = await container.renderToString(BarChart, { props });
  const parser = new new Window().DOMParser();
  return { html, doc: parser.parseFromString(html, "text/html") };
};

describe("BarChart", () => {
  it("R-S6 shows the sum of the steps, the target and the measured value", async () => {
    const { html, doc } = await render(fixtures.default ?? {});
    expect(html).toContain(">2 s<");
    expect(html).toContain("Target 2 s");
    expect(html).toContain("1.723 s");
    expect(doc.querySelector("svg")?.getAttribute("role")).toBe("img");
    expect(doc.querySelectorAll("rect[data-key]")).toHaveLength(3);
    expect(doc.querySelectorAll("path.target")).toHaveLength(1);
  });

  it("R-S6 gives each step a series colour and a legend key", async () => {
    const { doc } = await render(fixtures.default ?? {});
    const keys = [...doc.querySelectorAll("rect[data-key]")].map((r) =>
      r.getAttribute("data-key"),
    );
    expect(keys).toEqual(["s1", "s2", "done"]);
    expect(doc.querySelectorAll(".legend .key")).toHaveLength(3);
  });

  it("R-S6 writes no style attribute and no inline handler", async () => {
    for (const props of Object.values(fixtures)) {
      const { html } = await render(props);
      expect(html).not.toMatch(/\sstyle=|\son[a-z]+=/);
    }
  });
});
