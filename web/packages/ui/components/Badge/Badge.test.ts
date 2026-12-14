import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { Window } from "happy-dom";
import { describe, expect, it } from "vitest";
import Badge from "./Badge.astro";
import { fixtures } from "./Badge.fixtures.ts";

const container = await AstroContainer.create();
const render = async (props: Record<string, unknown>) => {
  const html = await container.renderToString(Badge, { props });
  const parser = new new Window().DOMParser();
  return { html, doc: parser.parseFromString(html, "text/html") };
};

describe("Badge", () => {
  it("R-S6 shows the label with the tone of the state", async () => {
    const { doc } = await render(fixtures.pass ?? {});
    const badge = doc.querySelector(".badge");
    expect(badge?.textContent).toBe("PASS");
    expect(badge?.getAttribute("data-tone")).toBe("pass");
  });

  it("R-S6 uses the neutral tone when no tone is given", async () => {
    const { doc } = await render({ label: "SKIP" });
    expect(doc.querySelector(".badge")?.getAttribute("data-tone")).toBe(
      "neutral",
    );
  });

  it("R-S6 writes no style attribute and no inline handler", async () => {
    for (const props of Object.values(fixtures)) {
      const { html } = await render(props);
      expect(html).not.toMatch(/\sstyle=|\son[a-z]+=/);
    }
  });
});
