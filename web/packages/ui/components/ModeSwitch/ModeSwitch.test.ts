import { experimental_AstroContainer as AstroContainer } from "astro/container";
import { Window } from "happy-dom";
import { describe, expect, it } from "vitest";
import ModeSwitch from "./ModeSwitch.astro";
import { fixtures } from "./ModeSwitch.fixtures.ts";

const container = await AstroContainer.create();
const render = async (props: Record<string, unknown>) => {
  const html = await container.renderToString(ModeSwitch, { props });
  const parser = new new Window().DOMParser();
  return parser.parseFromString(html, "text/html").querySelector("button");
};

describe("ModeSwitch", () => {
  it("R-S6 renders a button with the dark text, the label and the key T", async () => {
    const button = await render(fixtures.default ?? {});
    expect(button?.type).toBe("button");
    expect(button?.textContent).toBe("◐ Dark");
    expect(button?.getAttribute("aria-label")).toBe(
      "◐ Dark: Switch to light mode",
    );
    expect(button?.getAttribute("aria-keyshortcuts")).toBe("T");
    expect(button?.dataset.light).toBe("◑ Light");
    expect(button?.hasAttribute("data-ui-mode")).toBe(true);
  });

  it("R-S6 takes another key from the props", async () => {
    const button = await render(fixtures.otherKey ?? {});
    expect(button?.dataset.shortcut).toBe("m");
    expect(button?.getAttribute("aria-keyshortcuts")).toBe("M");
  });

  it("R-S6 writes no style attribute and no inline handler", async () => {
    for (const props of Object.values(fixtures)) {
      const html = await container.renderToString(ModeSwitch, { props });
      expect(html).not.toMatch(/\sstyle=|\son[a-z]+=/);
    }
  });
});
