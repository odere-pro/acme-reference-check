import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { Window } from "happy-dom";
import { describe, expect, it } from "vitest";
import ProgressBar from "./ProgressBar.astro";
import { fixtures } from "./ProgressBar.fixtures.ts";

const container = await AstroContainer.create();
const render = async (props: Record<string, unknown>) => {
  const html = await container.renderToString(ProgressBar, { props });
  const parser = new new Window().DOMParser();
  return { html, doc: parser.parseFromString(html, "text/html") };
};

describe("ProgressBar", () => {
  it("R-S6 writes a native progress element with a value and a label", async () => {
    const { doc } = await render(fixtures.default ?? {});
    const bar = doc.querySelector("progress");
    expect(bar?.getAttribute("value")).toBe("40");
    expect(bar?.getAttribute("max")).toBe("100");
    expect(bar?.getAttribute("aria-label")).toBe("Read so far");
    const text = doc.querySelector("[data-ui-progress-text]");
    expect(text?.textContent).toBe("40%");
    expect(text?.getAttribute("aria-hidden")).toBe("true");
    expect(
      doc.querySelector("[data-ui-progress]")?.getAttribute("data-text"),
    ).toBe("{percent}%");
  });

  it("R-S6 follows the scroll only with a template", async () => {
    const { doc } = await render(fixtures.full ?? {});
    expect(doc.querySelector("[data-ui-progress]")).toBeNull();
    expect(doc.querySelector("[data-ui-progress-text]")?.textContent).toBe(
      "100%",
    );
  });

  it("R-S6 keeps the value between 0 and the maximum", async () => {
    const { doc } = await render({ value: 140, label: "Read", text: "" });
    expect(doc.querySelector("progress")?.getAttribute("value")).toBe("100");
  });

  it("R-S6 writes no style attribute and no inline handler", async () => {
    for (const props of Object.values(fixtures)) {
      const { html } = await render(props);
      expect(html).not.toMatch(/\sstyle=|\son[a-z]+=/);
    }
  });
});
