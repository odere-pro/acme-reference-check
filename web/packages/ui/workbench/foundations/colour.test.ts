import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import type { Tree } from "../../tokens/build.ts";
import { AA, contrast, modeColours, PAIRS } from "../../tokens/contrast.ts";
import { checks, groups, ratioText, swatchesCss } from "./colour.ts";
import { FOUNDATIONS } from "./pages.ts";
import { GET } from "./swatches.ts";

const tokens = JSON.parse(
  readFileSync(
    join(import.meta.dirname, "..", "..", "tokens", "tokens.json"),
    "utf8",
  ),
) as Tree;

const sample: Tree = {
  core: {
    space: { one: { $type: "dimension", $value: "4px" } },
    color: { ink: { $type: "color", $value: "#010203" } },
  },
  "mode-dark": {
    color: {
      text: { $type: "color", $value: "#ffffff" },
      bg: { $type: "color", $value: "#000000" },
      series: { "1": { $type: "color", $value: "#123456" } },
    },
  },
  "mode-light": { color: { text: { $type: "color", $value: "#777777" } } },
  print: { color: { text: { $type: "color", $value: "#000" } } },
};

describe("colour foundation", () => {
  it("R-S6 gives one swatch for each colour token of the core set and of each mode set, from the tokens", () => {
    expect(groups(sample)).toEqual([
      {
        id: "core",
        swatches: [
          {
            name: "--ui-color-ink",
            value: "#010203",
            className: "swatch-core-color-ink",
          },
        ],
      },
      {
        id: "dark",
        swatches: [
          {
            name: "--ui-color-text",
            value: "#ffffff",
            className: "swatch-dark-color-text",
          },
          {
            name: "--ui-color-bg",
            value: "#000000",
            className: "swatch-dark-color-bg",
          },
          {
            name: "--ui-color-series-1",
            value: "#123456",
            className: "swatch-dark-color-series-1",
          },
        ],
      },
      {
        id: "light",
        swatches: [
          {
            name: "--ui-color-text",
            value: "#777777",
            className: "swatch-light-color-text",
          },
        ],
      },
    ]);
  });

  it("R-S6 shows each colour token of tokens.json in each mode", () => {
    const shown = groups(tokens);
    expect(shown.map((group) => group.id)).toEqual(["core", "dark", "light"]);
    const dark = shown.find((group) => group.id === "dark")?.swatches ?? [];
    expect(dark.map((swatch) => swatch.name)).toEqual(
      expect.arrayContaining([
        "--ui-color-bg",
        "--ui-color-on-bar",
        "--ui-color-series-6",
      ]),
    );
    const values = modeColours(tokens, "mode-light");
    const light = shown.find((group) => group.id === "light")?.swatches ?? [];
    expect(light.find((swatch) => swatch.name === "--ui-color-bg")?.value).toBe(
      values.bg,
    );
  });

  it.each(["mode-dark", "mode-light"])(
    "R-S6 checks each contrast pair of %s, and each pair of tokens.json passes",
    (mode) => {
      const result = checks(tokens, mode);
      expect(result.map(({ text, ground }) => [text, ground])).toEqual(PAIRS);
      expect(result.every((check) => check.pass)).toBe(true);
    },
  );

  it("R-S6 gives PASS at 4.5:1 and more, and FAIL below it", () => {
    const pair = (text: string): Tree => ({
      "mode-x": {
        color: { text: { $value: text }, bg: { $value: "#ffffff" } },
      },
    });
    const first = (text: string) => checks(pair(text), "mode-x")[0];
    expect(first("#767676")?.ratio).toBeCloseTo(4.54, 2);
    expect(first("#767676")?.pass).toBe(true);
    expect(first("#777777")?.ratio).toBeCloseTo(4.48, 2);
    expect(first("#777777")?.pass).toBe(false);
  });

  it("R-S6 uses the contrast function of tokens/contrast.ts for each pair", () => {
    const result = checks(tokens, "mode-dark");
    const colours = modeColours(tokens, "mode-dark");
    for (const check of result) {
      const ratio = contrast(
        colours[check.text] ?? "",
        colours[check.ground] ?? "",
      );
      expect(check.ratio).toBe(ratio);
      expect(check.pass).toBe(ratio >= AA);
    }
  });

  it("R-S6 marks a pair FAIL when its contrast is below 4.5:1 or a colour is missing", () => {
    const low: Tree = {
      "mode-x": {
        color: {
          text: { $value: "#777777" },
          bg: { $value: "#888888" },
          surface: { $value: "#000000" },
        },
      },
    };
    const result = checks(low, "mode-x");
    const pair = (text: string, ground: string) =>
      result.find((check) => check.text === text && check.ground === ground);
    expect(pair("text", "bg")?.pass).toBe(false);
    expect(pair("text", "surface")?.pass).toBe(true);
    expect(pair("text", "raised")?.pass).toBe(false);
    expect(Number.isNaN(pair("text", "raised")?.ratio)).toBe(true);
    const noText = checks(
      { "mode-x": { color: { bg: { $value: "#000" } } } },
      "mode-x",
    );
    expect(noText[0]?.pass).toBe(false);
  });

  it("R-S6 writes a ratio as N.NN:1, and n/a when a colour is missing", () => {
    expect(ratioText(4.5432)).toBe("4.54:1");
    expect(ratioText(Number.NaN)).toBe("n/a");
  });

  it("R-S6 writes one class for each swatch in swatches.css", () => {
    expect(swatchesCss(sample)).toBe(
      [
        ".swatch-core-color-ink {\n  background-color: #010203;\n}\n",
        ".swatch-dark-color-text {\n  background-color: #ffffff;\n}\n",
        ".swatch-dark-color-bg {\n  background-color: #000000;\n}\n",
        ".swatch-dark-color-series-1 {\n  background-color: #123456;\n}\n",
        ".swatch-light-color-text {\n  background-color: #777777;\n}\n",
      ].join("\n"),
    );
  });

  it("R-S6 serves swatches.css as a CSS file made from tokens.json", async () => {
    const response = GET();
    expect(response.headers.get("Content-Type")).toBe("text/css");
    expect(await response.text()).toBe(swatchesCss(tokens));
  });

  it("R-S6 lists the colour page as a foundation page", () => {
    expect(FOUNDATIONS).toContainEqual({
      name: "Colour",
      page: "foundations/colour/",
    });
  });

  it("R-S6 keeps no copy of a token value and no style attribute in the foundation files", () => {
    const dir = import.meta.dirname;
    const files = readdirSync(dir).filter((name) => !name.endsWith(".test.ts"));
    expect(files).toContain("colour.astro");
    for (const name of files) {
      const text = readFileSync(join(dir, name), "utf8");
      expect(text, name).not.toMatch(/#[0-9a-f]{3,8}\b/i);
      expect(text, name).not.toMatch(/\bstyle=/);
      expect(text, name).not.toMatch(/\b(rgb|hsl|hwb|lab|lch|oklab|oklch)a?\(/);
    }
  });
});
