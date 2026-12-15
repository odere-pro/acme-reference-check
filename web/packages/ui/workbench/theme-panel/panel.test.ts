import { afterEach, describe, expect, it, vi } from "vitest";
import type { Tree } from "../../tokens/build.ts";
import tokens from "../../tokens/tokens.json";
import { panelData, type PanelData } from "./data.ts";
import { checks, mount, openPanel } from "./panel.ts";
import source from "./panel.ts?raw";

const data: PanelData = {
  modes: {
    dark: { bg: "#121212", surface: "#171717", text: "#ededed" },
    light: { bg: "#ffffff", surface: "#fafafa", text: "#1a1a1a" },
  },
  space: { "--ui-space-1": "8px" },
  radius: { "--ui-radius-sm": "2px" },
  tokens: {
    core: { space: { 1: { $type: "dimension", $value: "8px" } } },
    "mode-dark": { color: { bg: { $type: "color", $value: "#121212" } } },
  },
};

const root = document.documentElement;
const panel = () => document.querySelector<HTMLElement>(".ui-theme-panel");
const input = (name: string) =>
  document.querySelector<HTMLInputElement>(`input[name="${name}"]`);
const change = (name: string, value: string) => {
  const node = input(name);
  if (!node) throw new Error(name);
  node.value = value;
  node.dispatchEvent(new Event("input", { bubbles: true }));
};

afterEach(() => {
  panel()?.remove();
  root.removeAttribute("style");
  delete root.dataset.theme;
  vi.unstubAllGlobals();
});

describe("theme panel", () => {
  it("R-S6 lists the colour tokens of the mode and the space and radius tokens as labelled fields", () => {
    mount(document, data, "light", () => undefined);
    const node = panel();
    expect(node?.getAttribute("role")).toBe("dialog");
    expect(node?.getAttribute("aria-label")).toBe("Theme panel");
    expect(input("--ui-color-bg")?.type).toBe("color");
    expect(input("--ui-color-bg")?.value).toBe("#ffffff");
    expect(input("--ui-space-1")?.value).toBe("8px");
    expect(input("--ui-radius-sm")?.value).toBe("2px");
    const label = document.querySelector(
      `label[for="${input("--ui-space-1")?.id}"]`,
    );
    expect(label?.textContent).toBe("--ui-space-1");
    expect(document.activeElement).toBe(input("--ui-color-bg"));
  });

  it("R-S6 gives a colour field the long hex form of a short colour token", () => {
    mount(document, panelData(tokens as Tree), "light", () => undefined);
    expect(input("--ui-color-surface")?.value).toBe("#ffffff");
    expect(input("--ui-color-on-bar")?.value).toBe("#ffffff");
  });

  it("R-S6 sets the custom property on the root and keeps the change", () => {
    const shown = mount(document, data, "dark", () => undefined);
    change("--ui-space-1", "10px");
    change("--ui-color-bg", "#000000");
    expect(root.style.getPropertyValue("--ui-space-1")).toBe("10px");
    expect(root.style.getPropertyValue("--ui-color-bg")).toBe("#000000");
    expect(Object.fromEntries(shown.changes)).toEqual({
      "--ui-space-1": "10px",
      "--ui-color-bg": "#000000",
    });
  });

  it("R-S6 shows PASS or FAIL for each pair of the changed colour", () => {
    mount(document, data, "dark", () => undefined);
    change("--ui-color-text", "#202020");
    const rows = [
      ...document.querySelectorAll(".ui-theme-panel [role=status] li"),
    ];
    expect(rows.map((row) => row.textContent)).toEqual([
      "text on bg: 1.15:1 FAIL",
      "text on surface: 1.10:1 FAIL",
      "text on raised: n/a FAIL",
    ]);
    change("--ui-color-text", "#ffffff");
    expect(
      document.querySelector(".ui-theme-panel [role=status] li")?.textContent,
    ).toBe("text on bg: 18.73:1 PASS");
    change("--ui-space-1", "9px");
    expect(
      document.querySelectorAll(".ui-theme-panel [role=status] li"),
    ).toHaveLength(0);
  });

  it("R-S6 closes on a mode switch and removes the colour changes only", async () => {
    const closed: string[] = [];
    mount(document, data, "dark", () => closed.push("x"));
    change("--ui-color-bg", "#000000");
    change("--ui-space-1", "10px");
    root.dataset.theme = "light";
    await new Promise((done) => setTimeout(done, 0));
    expect(panel()).toBeNull();
    expect(closed).toEqual(["x"]);
    expect(root.style.getPropertyValue("--ui-color-bg")).toBe("");
    expect(root.style.getPropertyValue("--ui-space-1")).toBe("10px");
  });

  it("R-S6 gives the focus back to the element that had it", () => {
    const button = document.createElement("button");
    document.body.append(button);
    button.focus();
    mount(document, data, "dark", () => undefined);
    expect(document.activeElement).toBe(input("--ui-color-bg"));
    panel()?.querySelector("button")?.click();
    expect(document.activeElement).toBe(button);
    button.remove();
  });

  it("R-S6 checks only the pairs that use the colour", () => {
    const pairs = checks({ bg: "#000000", text: "#ffffff" }, "bg");
    expect(pairs.every((check) => check.pair.endsWith(" on bg"))).toBe(true);
    expect(pairs[0]).toEqual({ pair: "text on bg", ratio: 21, pass: true });
    expect(checks({}, "series")).toEqual([]);
  });

  it("R-S6 closes on the Close button and on Escape, and calls back", () => {
    const closed: string[] = [];
    mount(document, data, "dark", () => closed.push("x"));
    panel()?.querySelector("button")?.click();
    expect(panel()).toBeNull();
    const shown = mount(document, data, "dark", () => closed.push("y"));
    input("--ui-space-1")?.dispatchEvent(
      new KeyboardEvent("keydown", { key: "Escape", bubbles: true }),
    );
    expect(panel()).toBeNull();
    shown.close();
    mount(document, data, "dark", () => closed.push("z"));
    input("--ui-space-1")?.dispatchEvent(
      new KeyboardEvent("keydown", { key: "a", bubbles: true }),
    );
    expect(panel()).not.toBeNull();
    expect(closed).toEqual(["x", "y"]);
  });

  it("R-S6 loads the data file and opens in the mode of the page", async () => {
    const fetch = vi.fn(async () => new Response(JSON.stringify(data)));
    vi.stubGlobal("fetch", fetch);
    root.dataset.theme = "light";
    await openPanel(document, "/design/theme-panel.json", () => undefined);
    expect(fetch).toHaveBeenCalledWith("/design/theme-panel.json");
    expect(input("--ui-color-bg")?.value).toBe("#ffffff");
  });

  it("R-S6 opens in the system mode when the page has no stored mode", async () => {
    vi.stubGlobal("fetch", async () => new Response(JSON.stringify(data)));
    const media = vi
      .spyOn(window, "matchMedia")
      .mockReturnValue({ matches: true } as MediaQueryList);
    await openPanel(document, "/x.json", () => undefined);
    expect(panel()?.querySelector("h2")?.textContent).toBe("Theme: light");
    panel()?.remove();
    media.mockReturnValue({ matches: false } as MediaQueryList);
    await openPanel(document, "/x.json", () => undefined);
    expect(panel()?.querySelector("h2")?.textContent).toBe("Theme: dark");
    media.mockRestore();
  });

  it("R-S6 opens no panel when the data file does not load", async () => {
    for (const body of ["x", JSON.stringify(data)]) {
      vi.stubGlobal("fetch", async () => new Response(body, { status: 404 }));
      await expect(
        openPanel(document, "/x.json", () => undefined),
      ).rejects.toThrow("theme panel data");
      expect(panel()).toBeNull();
    }
  });

  it("R-S6 saves the changed tokens with the Save button and shows the result", async () => {
    const trees: unknown[] = [];
    const listeners = new Map<string, (event: Event) => void>();
    const env = {
      events: () => ({
        addEventListener: (type: string, listener: (event: Event) => void) =>
          void listeners.set(type, listener),
        close: () => undefined,
      }),
      post: async () => new Response("{}"),
      download: (_name: string, text: string) => trees.push(JSON.parse(text)),
      reload: () => undefined,
    };
    mount(document, data, "dark", () => undefined, env);
    const save = [...(panel()?.querySelectorAll("button") ?? [])].find(
      (button) => button.textContent === "Save tokens",
    );
    const note = () => panel()?.querySelector("[role=status] p")?.textContent;
    save?.click();
    expect(note()).toBe("No change");
    change("--ui-space-1", "1px;}");
    save?.click();
    expect(note()).toBe("Save refused: value");
    change("--ui-space-1", "10px");
    change("--ui-color-bg", "#000000");
    save?.click();
    expect(note()).toBe("Saving");
    expect(save?.disabled).toBe(true);
    listeners.get("error")?.(new Event("error"));
    await new Promise((done) => setTimeout(done, 0));
    expect(note()).toBe("Downloaded tokens.json");
    expect(save?.disabled).toBe(false);
    expect(trees).toEqual([
      {
        core: { space: { 1: { $type: "dimension", $value: "10px" } } },
        "mode-dark": { color: { bg: { $type: "color", $value: "#000000" } } },
      },
    ]);
  });

  it("R-S6 builds the nodes with no HTML string", () => {
    expect(source).not.toMatch(
      /innerHTML|outerHTML|insertAdjacentHTML|document\.write/,
    );
  });
});
