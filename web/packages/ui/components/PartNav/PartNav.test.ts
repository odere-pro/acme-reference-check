import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { Window } from "happy-dom";
import { describe, expect, it } from "vitest";
import PartNav from "./PartNav.astro";
import { fixtures } from "./PartNav.fixtures.ts";

const container = await AstroContainer.create();
const render = async (
  props: Record<string, unknown>,
  slots: Record<string, string> = {},
) => {
  const html = await container.renderToString(PartNav, { props, slots });
  const parser = new new Window().DOMParser();
  return { html, doc: parser.parseFromString(html, "text/html") };
};

describe("PartNav", () => {
  it("R-S6 lists each part with its text, and writes the first counter", async () => {
    const { doc } = await render(fixtures.default ?? {});
    const links = [...doc.querySelectorAll("a[data-part-link]")];
    expect(links.map((a) => a.getAttribute("href"))).toEqual([
      "#overview",
      "#try",
    ]);
    expect(links[1]?.textContent?.trim()).toBe("2 Try it · 5 min");
    const counter = doc.querySelector("[data-ui-counter]");
    expect(counter?.getAttribute("data-text")).toBe("Part {part} of {total}");
    expect(counter?.textContent).toBe("Part 1 of 2");
  });

  it("R-S6 puts the slot between the list and the counter", async () => {
    const { doc } = await render(fixtures.default ?? {}, {
      default: '<p id="bar">bar</p>',
    });
    const bar = doc.querySelector("#bar");
    expect(bar?.previousElementSibling?.tagName).toBe("NAV");
    expect(bar?.nextElementSibling?.hasAttribute("data-ui-counter")).toBe(true);
  });

  it("R-S6 writes no style attribute and no inline handler", async () => {
    for (const props of Object.values(fixtures)) {
      const { html } = await render(props);
      expect(html).not.toMatch(/\sstyle=|\son[a-z]+=/);
    }
  });
});
