import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { Window } from "happy-dom";
import { describe, expect, it } from "vitest";
import Lead from "./Lead.astro";
import { fixtures } from "./Lead.fixtures.ts";

const container = await AstroContainer.create();
const render = async (props: Record<string, unknown>) => {
  const html = await container.renderToString(Lead, { props });
  const parser = new new Window().DOMParser();
  return { html, doc: parser.parseFromString(html, "text/html") };
};

describe("Lead", () => {
  it("R-S6 shows the opening sentence of a part", async () => {
    const { doc } = await render(fixtures.default ?? {});
    expect(doc.querySelector("p.lead")?.textContent).toBe(
      "One sentence that tells the reader what the part shows.",
    );
  });

  it("R-S6 writes no style attribute and no inline handler", async () => {
    for (const props of Object.values(fixtures)) {
      const { html } = await render(props);
      expect(html).not.toMatch(/\sstyle=|\son[a-z]+=/);
    }
  });
});
