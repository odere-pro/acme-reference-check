import { readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import type { Tree } from "./build.ts";
import { contrast, modeColours } from "./contrast.ts";

const tokens = JSON.parse(
  readFileSync(join(import.meta.dirname, "tokens.json"), "utf8"),
) as Tree;
const TEXT = [
  "text",
  "muted",
  "accent",
  "link",
  "pass",
  "fail",
  "warn",
  "neutral",
];
const GROUNDS = ["bg", "surface", "raised"];

describe("contrast", () => {
  it("R-S6 gives 21 for black on white and 1 for one colour on itself", () => {
    expect(contrast("#000000", "#ffffff")).toBeCloseTo(21, 5);
    expect(contrast("#000", "#fff")).toBeCloseTo(21, 5);
    expect(contrast("#7aa7ff", "#7aa7ff")).toBe(1);
  });

  it.each(["mode-dark", "mode-light"])(
    "R-S6 keeps each text colour at 4.5:1 or more in %s",
    (mode) => {
      const colours = modeColours(tokens, mode);
      for (const text of TEXT) {
        for (const ground of GROUNDS) {
          expect(
            contrast(colours[text] ?? "", colours[ground] ?? ""),
            `${text} on ${ground}`,
          ).toBeGreaterThanOrEqual(4.5);
        }
      }
    },
  );

  it("R-S6 keeps the text on a bar and on the accent at 4.5:1 or more", () => {
    for (const mode of ["mode-dark", "mode-light"]) {
      const colours = modeColours(tokens, mode);
      expect(
        contrast(colours["on-bar"] ?? "", colours.done ?? ""),
      ).toBeGreaterThanOrEqual(4.5);
      expect(
        contrast(colours.surface ?? "", colours.accent ?? ""),
      ).toBeGreaterThanOrEqual(4.5);
    }
  });
});
