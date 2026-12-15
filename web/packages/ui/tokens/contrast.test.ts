import { readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import type { Tree } from "./build.ts";
import { AA, contrast, modeColours, PAIRS } from "./contrast.ts";

const tokens = JSON.parse(
  readFileSync(join(import.meta.dirname, "tokens.json"), "utf8"),
) as Tree;

describe("contrast", () => {
  it("R-S6 gives 21 for black on white and 1 for one colour on itself", () => {
    expect(contrast("#000000", "#ffffff")).toBeCloseTo(21, 5);
    expect(contrast("#000", "#fff")).toBeCloseTo(21, 5);
    expect(contrast("#7aa7ff", "#7aa7ff")).toBe(1);
  });

  it("R-S6 checks each text colour on each ground, the text on a bar and the text on the accent", () => {
    const text = [
      "text",
      "muted",
      "accent",
      "link",
      "pass",
      "fail",
      "warn",
      "neutral",
    ];
    const grounds = ["bg", "surface", "raised"];
    expect(PAIRS).toEqual([
      ...text.flatMap((name) => grounds.map((ground) => [name, ground])),
      ["on-bar", "done"],
      ["surface", "accent"],
    ]);
    expect(AA).toBe(4.5);
  });

  it.each(["mode-dark", "mode-light"])(
    "R-S6 keeps each contrast pair at 4.5:1 or more in %s",
    (mode) => {
      const colours = modeColours(tokens, mode);
      for (const [text, ground] of PAIRS) {
        expect(
          contrast(colours[text] ?? "", colours[ground] ?? ""),
          `${text} on ${ground}`,
        ).toBeGreaterThanOrEqual(AA);
      }
    },
  );
});
