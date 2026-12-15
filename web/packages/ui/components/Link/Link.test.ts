import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { Window } from "happy-dom";
import { describe, expect, it } from "vitest";
import Link from "./Link.astro";
import { fixtures } from "./Link.fixtures.ts";

const container = await AstroContainer.create();
const render = async (props: Record<string, unknown>) => {
  const html = await container.renderToString(Link, { props });
  const parser = new new Window().DOMParser();
  return { html, doc: parser.parseFromString(html, "text/html") };
};

describe("Link", () => {
  it("R-S6 links to the address with the text", async () => {
    const { doc } = await render(fixtures.default ?? {});
    const link = doc.querySelector("a");
    expect(link?.getAttribute("href")).toBe("#part-1");
    expect(link?.textContent).toBe("Read the part");
    expect(link?.hasAttribute("rel")).toBe(false);
    expect(link?.hasAttribute("target")).toBe(false);
  });

  it("R-S6 marks the current page and opens an external link in a new tab", async () => {
    const current = (await render(fixtures.current ?? {})).doc.querySelector(
      "a",
    );
    expect(current?.getAttribute("aria-current")).toBe("page");
    expect(current?.getAttribute("data-variant")).toBe("quiet");
    const external = (await render(fixtures.external ?? {})).doc.querySelector(
      "a",
    );
    expect(external?.getAttribute("target")).toBe("_blank");
    expect(external?.getAttribute("rel")).toBe("noopener");
  });

  it("R-S6 writes no style attribute and no inline handler", async () => {
    for (const props of Object.values(fixtures)) {
      const { html } = await render(props);
      expect(html).not.toMatch(/\sstyle=|\son[a-z]+=/);
    }
  });
});
