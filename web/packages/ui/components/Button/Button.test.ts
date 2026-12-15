import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { Window } from "happy-dom";
import { describe, expect, it } from "vitest";
import Button from "./Button.astro";
import { fixtures } from "./Button.fixtures.ts";

const container = await AstroContainer.create();
const render = async (props: Record<string, unknown>) => {
  const html = await container.renderToString(Button, { props });
  const parser = new new Window().DOMParser();
  return { html, doc: parser.parseFromString(html, "text/html") };
};

describe("Button", () => {
  it("R-S6 writes a button that does not submit a form", async () => {
    const { doc } = await render(fixtures.plain ?? {});
    const button = doc.querySelector("button");
    expect(button?.getAttribute("type")).toBe("button");
    expect(button?.textContent).toBe("Copy");
    expect(button?.hasAttribute("aria-pressed")).toBe(false);
  });

  it("R-S6 writes the pressed state and the value of a chip", async () => {
    const { doc } = await render(fixtures.chipOn ?? {});
    const button = doc.querySelector("button");
    expect(button?.getAttribute("aria-pressed")).toBe("true");
    expect(button?.getAttribute("data-variant")).toBe("chip");
    expect(button?.getAttribute("data-value")).toBe("PASS");
  });

  it("R-S6 writes no style attribute and no inline handler", async () => {
    for (const props of Object.values(fixtures)) {
      const { html } = await render(props);
      expect(html).not.toMatch(/\sstyle=|\son[a-z]+=/);
    }
  });
});
