import { readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import type { Tree } from "./build.ts";
import {
  AA,
  contrast,
  contrastFailures,
  modeColours,
  PAIRS,
} from "./contrast.ts";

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

  it("R-S6 holds the line at 4.5:1 for each pair, in the light mode too", () => {
    const set = (overrides: Record<string, string>): Tree => {
      const colours: Record<string, string> = {
        ...Object.fromEntries(
          ["text", "muted", "accent", "link", "pass", "fail", "warn"]
            .concat(["neutral", "done"])
            .map((key) => [key, "#000000"]),
        ),
        ...Object.fromEntries(
          ["bg", "surface", "raised", "on-bar"].map((key) => [key, "#ffffff"]),
        ),
        ...overrides,
      };
      const color = Object.fromEntries(
        Object.entries(colours).map(([key, value]) => [key, { $value: value }]),
      );
      return { "mode-dark": { color }, "mode-light": { color } };
    };
    const light = (overrides: Record<string, string>): Tree => ({
      ...set({}),
      "mode-light": set(overrides)["mode-light"],
    });
    expect(contrastFailures(set({}))).toEqual([]);
    expect(contrastFailures(light({ text: "#767676" }))).toEqual([]);
    expect(contrastFailures(light({ text: "#777777" }))).toEqual([
      "mode-light: text on bg",
      "mode-light: text on surface",
      "mode-light: text on raised",
    ]);
    expect(contrastFailures(light({ accent: "#777777" }))).toEqual([
      "mode-light: accent on bg",
      "mode-light: accent on surface",
      "mode-light: accent on raised",
      "mode-light: surface on accent",
    ]);
  });
});
