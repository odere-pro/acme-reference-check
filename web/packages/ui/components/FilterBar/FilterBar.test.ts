import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { Window } from "happy-dom";
import { describe, expect, it } from "vitest";
import FilterBar from "./FilterBar.astro";
import { fixtures } from "./FilterBar.fixtures.ts";

const container = await AstroContainer.create();
const render = async (props: Record<string, unknown>, slot?: string) => {
  const html = await container.renderToString(FilterBar, {
    props,
    ...(slot ? { slots: { default: slot } } : {}),
  });
  const parser = new new Window().DOMParser();
  return { html, doc: parser.parseFromString(html, "text/html") };
};

describe("FilterBar", () => {
  it("R-S6 writes one chip for each filter and a count for the table", async () => {
    const { doc } = await render(fixtures.default ?? {});
    const bar = doc.querySelector("[data-ui-filters]");
    expect(bar?.getAttribute("data-target")).toBe("runs");
    expect(bar?.getAttribute("data-count")).toBe("{shown} of {total} runs");
    const chips = [...doc.querySelectorAll("button[data-value]")];
    expect(chips.map((c) => c.getAttribute("data-value"))).toEqual([
      "",
      "PASS",
      "FAIL",
    ]);
    expect(chips[0]?.getAttribute("aria-pressed")).toBe("true");
    expect(doc.querySelector("output")).not.toBeNull();
  });

  it("R-S6 writes no style attribute and no inline handler", async () => {
    for (const props of Object.values(fixtures)) {
      const { html } = await render(props);
      expect(html).not.toMatch(/\sstyle=|\son[a-z]+=/);
    }
  });
});
