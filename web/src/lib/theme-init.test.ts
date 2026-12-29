import { readFileSync } from "node:fs";
import { runInNewContext } from "node:vm";
import { describe, expect, it } from "vitest";

const SCRIPT = readFileSync(
  new URL("../../public/theme-init.js", import.meta.url),
  "utf8",
);

interface Root {
  classes: string[];
  dataset: Record<string, string>;
  styles: Record<string, string>;
}

function run(
  stored: Record<string, string>,
  getItem = (key: string): string | null => stored[key] ?? null,
  setItem = (key: string, value: string): void => {
    stored[key] = value;
  },
): Root {
  const root: Root = { classes: [], dataset: {}, styles: {} };
  runInNewContext(SCRIPT, {
    document: {
      documentElement: {
        classList: { add: (name: string) => root.classes.push(name) },
        dataset: root.dataset,
        style: {
          setProperty: (name: string, value: string) => {
            root.styles[name] = value;
          },
        },
      },
    },
    localStorage: {
      getItem,
      setItem,
      removeItem: (key: string) => {
        Reflect.deleteProperty(stored, key);
      },
    },
  });
  return root;
}

describe("theme-init", () => {
  it("R-S5 marks the page as scripted and applies a saved mode", () => {
    const root = run({ "odere-pro-mode": "light" });
    expect(root.classes).toEqual(["js"]);
    expect(root.dataset).toEqual({ mode: "light" });
  });

  it("R-S5 moves a mode that the old site saved to the key of the kit, one time", () => {
    const stored: Record<string, string> = { theme: "light" };
    expect(run(stored).dataset).toEqual({ mode: "light" });
    expect(stored).toEqual({ "odere-pro-mode": "light" });
  });

  it("R-S5 prefers the new saved mode to the old one", () => {
    const stored = { theme: "light", "odere-pro-mode": "dark" };
    expect(run(stored).dataset).toEqual({ mode: "dark" });
    expect(stored).toEqual({ "odere-pro-mode": "dark" });
  });

  it("R-S5 applies the mode of the old site when the storage is full", () => {
    const root = run({ theme: "light" }, undefined, () => {
      throw new Error("full");
    });
    expect(root.dataset).toEqual({ mode: "light" });
  });

  it("R-S5 ignores an unknown saved mode", () => {
    expect(run({ "odere-pro-mode": "blue" }).dataset).toEqual({});
  });

  it("R-S5 keeps the default mode when the storage fails", () => {
    const root = run({}, () => {
      throw new Error("blocked");
    });
    expect(root.classes).toEqual(["js"]);
    expect(root.dataset).toEqual({});
  });

  it("R-S6 applies the saved width and state of each side column", () => {
    const root = run({
      "odere-pro-left-width": "55",
      "odere-pro-right-width": "100",
      "odere-pro-left-collapsed": "false",
      "odere-pro-right-collapsed": "true",
    });
    expect(root.styles).toEqual({
      "--ui-side-now-left": "0.55",
      "--ui-side-now-right": "1",
    });
    expect(root.dataset).toEqual({ rightCollapsed: "" });
  });

  it("R-S6 moves the width and state that the old side columns saved to the keys of the kit, one time", () => {
    const stored: Record<string, string> = {
      "site-left-share": "55",
      "site-right-share": "wide",
      "site-right-closed": "true",
    };
    const root = run(stored);
    expect(root.styles).toEqual({ "--ui-side-now-left": "0.55" });
    expect(root.dataset).toEqual({ rightCollapsed: "" });
    expect(stored).toEqual({
      "odere-pro-left-width": "55",
      "odere-pro-right-collapsed": "true",
    });
  });

  it("R-S6 ignores a saved width that is not a number from 0 to 100", () => {
    for (const share of ["", "-1", "101", "1e2", "wide"])
      expect(run({ "odere-pro-left-width": share }).styles).toEqual({});
  });
});
