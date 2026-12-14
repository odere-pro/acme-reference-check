import { readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { buildCss, type Tree } from "../../tokens/build.ts";
import { FOUNDATIONS, SCALE_PAGES } from "./pages.ts";
import { GET } from "./scales-css.ts";
import { scale, scalesCss, screens, themeCss, themes } from "./scales.ts";

const SCALES = ["type", "space", "radius"];

const tokens = JSON.parse(
  readFileSync(
    join(import.meta.dirname, "..", "..", "tokens", "tokens.json"),
    "utf8",
  ),
) as Tree;

const sample: Tree = {
  core: {
    size: { font: { big: { $type: "dimension", $value: "40px" } } },
    font: { weight: { bold: { $type: "fontWeight", $value: 700 } } },
    leading: { body: { $type: "number", $value: "{ratio.phi}" } },
    space: { one: { $type: "dimension", $value: "8px" } },
    gap: { two: { $type: "dimension", $value: "2px" } },
    radius: { sm: { $type: "dimension", $value: "4px" } },
    breakpoint: {
      mobile: { $value: "700px" },
      laptop: { $value: "1200px" },
      desktop: { $value: "1500px" },
      wide: { $value: "1900px" },
    },
  },
  "mode-dark": { color: { bg: { $value: "#000000" } } },
  "mode-light": {
    color: { bg: { $value: "#eeeeee" }, text: { $value: "#111111" } },
  },
  print: { color: { bg: { $value: "#ffffff" } } },
  "screen-wide": { width: { frame: { $value: "1100px" } } },
  "screen-mobile": { size: { lead: { $value: "18px" } } },
  $themes: [
    {
      id: "dark",
      selectedTokenSets: { core: "enabled", "mode-dark": "enabled" },
    },
    {
      id: "print",
      selectedTokenSets: {
        core: "enabled",
        "mode-light": "source",
        print: "enabled",
      },
    },
  ],
};

describe("scale foundations", () => {
  it("R-S6 gives the type rows from the font sizes, the weights and the leading", () => {
    expect(scale(sample, "type")).toEqual([
      {
        name: "--ui-size-font-big",
        value: "40px",
        className: "sample-size-font-big",
      },
      {
        name: "--ui-font-weight-bold",
        value: "700",
        className: "sample-font-weight-bold",
      },
      {
        name: "--ui-leading-body",
        value: "var(--ui-ratio-phi)",
        className: "sample-leading-body",
      },
    ]);
  });

  it("R-S6 gives the space rows and the radius rows from the core set", () => {
    expect(scale(sample, "space").map((row) => row.name)).toEqual([
      "--ui-space-one",
      "--ui-gap-two",
    ]);
    expect(scale(sample, "radius").map((row) => row.name)).toEqual([
      "--ui-radius-sm",
    ]);
  });

  it("R-S6 writes one class for each row that uses the token variable, not its value", () => {
    const css = scalesCss(sample);
    expect(css).toContain(
      ".sample-size-font-big {\n  font-size: var(--ui-size-font-big);\n}\n",
    );
    expect(css).toContain(
      ".sample-font-weight-bold {\n  font-weight: var(--ui-font-weight-bold);\n}\n",
    );
    expect(css).toContain(
      ".sample-leading-body {\n  line-height: var(--ui-leading-body);\n}\n",
    );
    expect(css).toContain(
      ".sample-space-one {\n  inline-size: var(--ui-space-one);\n}\n",
    );
    expect(css).toContain(
      ".sample-radius-sm {\n  border-radius: var(--ui-radius-sm);\n}\n",
    );
    expect(css).not.toContain("40px");
  });

  it("R-S6 reads the sets of each theme from $themes, with the core set left out", () => {
    expect(themes(sample)).toEqual([
      { id: "dark", sets: ["mode-dark"] },
      { id: "print", sets: ["mode-light", "print"] },
    ]);
    expect(themes(tokens).map((theme) => theme.id)).toEqual([
      "dark",
      "light",
      "print",
    ]);
  });

  it("R-S6 writes one theme class with the colours of its sets, and a later set wins", () => {
    expect(themeCss(sample)).toBe(
      [
        ".theme-dark {\n  color-scheme: dark;\n  --ui-color-bg: #000000;\n  background-color: var(--ui-color-bg);\n  color: var(--ui-color-text);\n}\n",
        ".theme-print {\n  color-scheme: light;\n  --ui-color-bg: #ffffff;\n  --ui-color-text: #111111;\n  background-color: var(--ui-color-bg);\n  color: var(--ui-color-text);\n}\n",
      ].join("\n"),
    );
  });

  it("R-S6 gives each screen set with the media query of tokens.css and its tokens", () => {
    const rows = screens(sample);
    expect(rows).toEqual([
      {
        set: "screen-wide",
        query: "(width >= 1900px)",
        tokens: [["--ui-width-frame", "1100px"]],
      },
      {
        set: "screen-mobile",
        query: "(width <= 699px)",
        tokens: [["--ui-size-lead", "18px"]],
      },
    ]);
    const css = buildCss(tokens);
    for (const row of screens(tokens))
      expect(css).toContain(`@media ${row.query}`);
    expect(screens(tokens)).toHaveLength(4);
  });

  it("R-S6 serves the scale and theme classes of tokens.json as one CSS file", async () => {
    const response = GET();
    expect(response.headers.get("Content-Type")).toBe("text/css");
    expect(await response.text()).toBe(
      `${scalesCss(tokens)}\n${themeCss(tokens)}`,
    );
  });

  it("R-S6 lists the type, space, radius, screens, modes and print pages", () => {
    expect(SCALE_PAGES).toEqual([
      "type",
      "space",
      "radius",
      "screens",
      "modes",
      "print",
    ]);
    expect(FOUNDATIONS.map((page) => page.page)).toEqual([
      "foundations/colour/",
      ...SCALE_PAGES.map((id) => `foundations/${id}/`),
    ]);
  });

  it.each(SCALES)(
    "R-S6 gives the %s rows of tokens.json, each with a token of tokens.css and a class of scales.css",
    (id) => {
      const rows = scale(tokens, id);
      expect(rows.length).toBeGreaterThan(0);
      const tokensCss = buildCss(tokens);
      const sheet = scalesCss(tokens);
      for (const row of rows) {
        expect(tokensCss).toContain(`${row.name}:`);
        expect(sheet).toContain(`.${row.className} {`);
      }
    },
  );

  it("R-S6 gives no scale rows for the pages that are not a scale", () => {
    for (const id of ["screens", "modes", "print", "nope"])
      expect(scale(tokens, id)).toEqual([]);
  });

  it("R-S6 gives each theme of tokens.json its colour scheme in scales.css", () => {
    const css = themeCss(tokens);
    expect(css).toMatch(/\.theme-dark \{\n {2}color-scheme: dark;/);
    expect(css).toMatch(/\.theme-light \{\n {2}color-scheme: light;/);
    expect(css).toMatch(/\.theme-print \{\n {2}color-scheme: light;/);
  });

  it("R-S6 gives nothing for an empty token tree", () => {
    expect(scalesCss({})).toBe("");
    expect(themeCss({})).toBe("");
    expect(screens({ core: {} })).toEqual([]);
  });

  it("R-S6 keeps each foundation page apart from the fixed routes, with a name", () => {
    expect(SCALE_PAGES).not.toContain("colour");
    for (const id of SCALE_PAGES) expect(id).toMatch(/^[a-z]+$/);
    const pages = FOUNDATIONS.map((item) => item.page);
    expect(new Set(pages).size).toBe(pages.length);
    expect(FOUNDATIONS).toContainEqual({
      name: "Screens",
      page: "foundations/screens/",
    });
  });
});
