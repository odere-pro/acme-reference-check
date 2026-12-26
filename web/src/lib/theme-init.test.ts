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
}

function run(
  stored: Record<string, string>,
  getItem = (key: string): string | null => stored[key] ?? null,
): Root {
  const root: Root = { classes: [], dataset: {} };
  runInNewContext(SCRIPT, {
    document: {
      documentElement: {
        classList: { add: (name: string) => root.classes.push(name) },
        dataset: root.dataset,
      },
    },
    localStorage: {
      getItem,
      setItem: (key: string, value: string) => {
        stored[key] = value;
      },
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
});
