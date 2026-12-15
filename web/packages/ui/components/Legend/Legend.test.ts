import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { Window } from "happy-dom";
import { describe, expect, it } from "vitest";
import Legend from "./Legend.astro";
import { fixtures } from "./Legend.fixtures.ts";

const container = await AstroContainer.create();
const render = async (props: Record<string, unknown>) => {
  const html = await container.renderToString(Legend, { props });
  const parser = new new Window().DOMParser();
  return { html, doc: parser.parseFromString(html, "text/html") };
};

describe("Legend", () => {
  it("R-S6 writes one key for each item, hidden from a screen reader", async () => {
    const { doc } = await render(fixtures.series ?? {});
    const keys = [...doc.querySelectorAll(".key")];
    expect(keys.map((k) => k.getAttribute("data-key"))).toEqual([
      "s1",
      "s2",
      "done",
    ]);
    expect(keys.every((k) => k.getAttribute("aria-hidden") === "true")).toBe(
      true,
    );
    expect(doc.querySelector(".legend")?.textContent).toContain("Measured");
  });

  it("R-S6 writes no style attribute and no inline handler", async () => {
    for (const props of Object.values(fixtures)) {
      const { html } = await render(props);
      expect(html).not.toMatch(/\sstyle=|\son[a-z]+=/);
    }
  });
});
