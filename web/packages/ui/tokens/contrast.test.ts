import { readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import type { Tree } from "./build.ts";
import { contrast, contrastFailures } from "./contrast.ts";

const tokens = JSON.parse(
  readFileSync(join(import.meta.dirname, "tokens.json"), "utf8"),
) as Tree;
describe("contrast", () => {
  it("R-S6 gives 21 for black on white and 1 for one colour on itself", () => {
    expect(contrast("#000000", "#ffffff")).toBeCloseTo(21, 5);
    expect(contrast("#000", "#fff")).toBeCloseTo(21, 5);
    expect(contrast("#7aa7ff", "#7aa7ff")).toBe(1);
  });

  it("R-S6 keeps each text colour at 4.5:1 or more on each ground, on a bar and on the accent, in each mode", () => {
    expect(contrastFailures(tokens)).toEqual([]);
  });

  it("R-S6 names each pair below 4.5:1 and each colour that is missing", () => {
    const dark = tokens["mode-dark"] as Tree;
    const color = { ...(dark.color as Tree) };
    color.text = { $type: "color", $value: "#121212" };
    delete color.done;
    const failures = contrastFailures({
      ...tokens,
      "mode-dark": { ...dark, color },
    });
    expect(failures).toEqual([
      "mode-dark: text on bg",
      "mode-dark: text on surface",
      "mode-dark: text on raised",
      "mode-dark: on-bar on done",
    ]);
  });
});
