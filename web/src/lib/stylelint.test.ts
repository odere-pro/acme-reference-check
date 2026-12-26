import { join } from "node:path";
import stylelint from "stylelint";
import { describe, expect, it } from "vitest";

const WEB = join(import.meta.dirname, "..", "..");
const PAGE = "src/pages/x.astro";
const DIAGRAM = "src/features/architecture/Diagram.astro";
const COLOURS = "src/features/architecture/diagram-colours.css";
const FRAME = "src/layouts/site-frame.css";
const REVIEW = "src/features/data-review/Review.astro";
const MIX = "color: color-mix(in srgb, var(--ui-color-pass) 10%, transparent);";

async function sheet(file: string, css: string): Promise<string[]> {
  const result = await stylelint.lint({
    code: file.endsWith(".astro")
      ? `<div class="x"></div>\n<style>\n${css}</style>\n`
      : css,
    codeFilename: join(WEB, file),
    configBasedir: WEB,
  });
  const first = result.results[0];
  expect(first?.invalidOptionWarnings ?? []).toEqual([]);
  return (first?.warnings ?? []).map((w) => w.rule);
}

function rules(file: string, css: string): Promise<string[]> {
  return sheet(file, `.x {\n  ${css}\n}\n`);
}

describe("the Stylelint gate of the site", () => {
  it("R-S6 refuses a hex colour in web/src", async () => {
    expect(await rules("src/features/x/X.astro", "color: #fff;")).toContain(
      "color-no-hex",
    );
  });

  it("R-S6 refuses a named colour in web/src", async () => {
    expect(await rules(PAGE, "color: red;")).toContain("color-named");
  });

  it("R-S6 refuses a colour function in web/src", async () => {
    const fns = [
      "rgb(0 0 0)",
      "hsl(0 0% 0%)",
      "oklch(0 0 0)",
      "color(srgb 1 0 0)",
      "light-dark(var(--a), var(--b))",
    ];
    for (const fn of fns) {
      expect(await rules(PAGE, `color: ${fn};`)).toContain(
        "function-disallowed-list",
      );
    }
    expect(await rules(PAGE, MIX)).toContain("function-disallowed-list");
  });

  it("R-S6 refuses a length unit in web/src", async () => {
    for (const value of ["margin: 4px;", "width: 2rem;", "gap: 1em;"]) {
      expect(await rules(PAGE, value)).toContain("unit-allowed-list");
    }
  });

  it("R-S6 refuses a hex colour and a length unit in a CSS file of web/src", async () => {
    const found = await rules("src/styles/x.css", "color: #fff; margin: 4px;");
    expect(found).toContain("color-no-hex");
    expect(found).toContain("unit-allowed-list");
  });

  it("R-S6 does not let a disable comment turn the gate off", async () => {
    const css = "/* stylelint-disable */\n.x {\n  color: #fff;\n}\n";
    expect(await sheet(PAGE, css)).toContain("color-no-hex");
  });

  it("R-S6 accepts a token, a percent, a fraction and a time in web/src", async () => {
    expect(
      await rules(
        PAGE,
        "color: var(--ui-color-text); width: 100%; grid-template-columns: 1fr 2fr; transition: color 0.2s;",
      ),
    ).toEqual([]);
  });

  it("R-S6 lets the diagram mix its colours and nothing else", async () => {
    expect(await rules(DIAGRAM, MIX)).toEqual([]);
    expect(await rules(DIAGRAM, "color: #fff;")).toContain("color-no-hex");
    expect(await rules(DIAGRAM, "color: rgb(0 0 0);")).toContain(
      "function-disallowed-list",
    );
  });

  it("R-S6 lets the diagram colours file set only the values of the diagram", async () => {
    expect(await rules(COLOURS, "--diagram-text: #ededed;")).toEqual([]);
    expect(await rules(COLOURS, "color: #ededed;")).toContain(
      "property-disallowed-list",
    );
    expect(await rules(COLOURS, "--other: #ededed;")).toContain(
      "property-disallowed-list",
    );
  });

  it("R-S6 lets the site frame use px only in a container width", async () => {
    const css = (value: string) =>
      sheet(
        FRAME,
        `@container x (width < 880px) {\n  .x {\n    ${value}\n  }\n}\n`,
      );
    expect(await css("width: 100%;")).toEqual([]);
    expect(await css("margin: 4px;")).toContain(
      "declaration-property-unit-allowed-list",
    );
  });

  it("R-S6 lets Review use px only in its 767px width breakpoint", async () => {
    const media = (query: string) =>
      sheet(REVIEW, `${query} {\n  .x {\n    width: 100%;\n  }\n}\n`);
    expect(await media("@media (width <= 767px)")).toEqual([]);
    expect(await media("@media (width <= 500px)")).toContain(
      "media-feature-name-value-allowed-list",
    );
    expect(await media("@media (height <= 767px)")).toContain(
      "media-feature-name-unit-allowed-list",
    );
    expect(await media("@container (width > 400px)")).toContain(
      "at-rule-disallowed-list",
    );
    expect(await rules(REVIEW, "margin: 4px;")).toContain(
      "declaration-property-unit-allowed-list",
    );
    expect(await rules(REVIEW, "--x: 4px;")).toContain(
      "declaration-property-unit-allowed-list",
    );
  });
});
