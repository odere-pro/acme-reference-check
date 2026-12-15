import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { Window } from "happy-dom";
import { describe, expect, it } from "vitest";
import Toc from "./Toc.astro";
import { fixtures } from "./Toc.fixtures.ts";

const container = await AstroContainer.create();
const render = async (props: Record<string, unknown>) => {
  const html = await container.renderToString(Toc, { props });
  const parser = new new Window().DOMParser();
  return { html, doc: parser.parseFromString(html, "text/html") };
};

describe("Toc", () => {
  it("R-S6 lists the sections of one part as links in a named navigation", async () => {
    const { doc } = await render(fixtures.default ?? {});
    const nav = doc.querySelector("nav[data-toc]");
    expect(nav?.getAttribute("data-toc")).toBe("1");
    expect(nav?.getAttribute("aria-label")).toBe("On this part");
    const links = [...doc.querySelectorAll("a")].map((a) =>
      a.getAttribute("href"),
    );
    expect(links).toEqual(["#setup", "#run"]);
  });

  it("R-S6 writes no style attribute and no inline handler", async () => {
    for (const props of Object.values(fixtures)) {
      const { html } = await render(props);
      expect(html).not.toMatch(/\sstyle=|\son[a-z]+=/);
    }
  });
});
