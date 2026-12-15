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

function run(getItem: () => string | null): Root {
  const root: Root = { classes: [], dataset: {} };
  runInNewContext(SCRIPT, {
    document: {
      documentElement: {
        classList: { add: (name: string) => root.classes.push(name) },
        dataset: root.dataset,
      },
    },
    localStorage: { getItem },
  });
  return root;
}

describe("theme-init", () => {
  it("R-S5 marks the page as scripted and applies a saved mode", () => {
    const root = run(() => "light");
    expect(root.classes).toEqual(["js"]);
    expect(root.dataset).toEqual({ theme: "light" });
  });

  it("R-S5 ignores an unknown saved mode", () => {
    expect(run(() => "blue").dataset).toEqual({});
  });

  it("R-S5 keeps the default mode when the storage fails", () => {
    const root = run(() => {
      throw new Error("blocked");
    });
    expect(root.classes).toEqual(["js"]);
    expect(root.dataset).toEqual({});
  });
});
