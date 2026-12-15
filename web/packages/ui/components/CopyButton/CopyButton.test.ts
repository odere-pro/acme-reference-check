import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { Window } from "happy-dom";
import { describe, expect, it } from "vitest";
import CopyButton from "./CopyButton.astro";
import { fixtures } from "./CopyButton.fixtures.ts";

const container = await AstroContainer.create();
const render = async (props: Record<string, unknown>, slot?: string) => {
  const html = await container.renderToString(CopyButton, {
    props,
    ...(slot ? { slots: { default: slot } } : {}),
  });
  const parser = new new Window().DOMParser();
  return { html, doc: parser.parseFromString(html, "text/html") };
};

describe("CopyButton", () => {
  it("R-S6 puts a copy button next to the code of the slot", async () => {
    const { doc } = await render(
      fixtures.default ?? {},
      "<pre><code>make check</code></pre>",
    );
    const button = doc.querySelector("button[data-ui-copy]");
    expect(button?.getAttribute("type")).toBe("button");
    expect(button?.textContent).toBe("Copy");
    expect(button?.getAttribute("data-done")).toBe("Copied");
    expect(doc.querySelector("pre")?.textContent).toBe("make check");
  });

  it("R-S6 writes no style attribute and no inline handler", async () => {
    for (const props of Object.values(fixtures)) {
      const { html } = await render(props);
      expect(html).not.toMatch(/\sstyle=|\son[a-z]+=/);
    }
  });
});
