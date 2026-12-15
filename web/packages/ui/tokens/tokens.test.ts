import { mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { buildCss, cssName, render, writeCss, type Tree } from "./build.ts";
import { definedNames, lintFiles, lintPackage, unknownUses } from "./lint.ts";

const tokens = JSON.parse(
  readFileSync(join(import.meta.dirname, "tokens.json"), "utf8"),
) as Tree;
const css = buildCss(tokens);
const root = join(import.meta.dirname, "..");

describe("tokens", () => {
  it("R-S6 writes each token with the ui prefix and keeps the dark mode as the default", () => {
    expect(css).toContain(
      ':root,\n:root[data-theme="dark"] {\n  color-scheme: dark;\n\n  --ui-color-bg: #121212;',
    );
    expect(css).toContain("--ui-color-accent: #d97757;");
    expect(css).toContain("--ui-color-series-3: #6cc5c0;");
  });

  it("R-S6 writes the light mode for the system choice and for the stored choice", () => {
    expect(css).toContain(
      '@media (prefers-color-scheme: light) {\n  :root:not([data-theme="dark"]) {',
    );
    expect(css).toContain(
      ':root[data-theme="light"] {\n  color-scheme: light;',
    );
    expect(css.match(/--ui-color-accent: #a84d2b;/g)).toHaveLength(3);
  });

  it("R-S6 writes the golden ratio type scale, the print colours and the screen widths", () => {
    expect(css).toContain("--ui-size-font-step-3: 44.5px;");
    expect(css).toContain("--ui-leading-text: var(--ui-ratio-phi);");
    expect(css).toContain("@media print {\n  :root,\n  :root[data-theme] {");
    expect(css).toContain(
      "@media (width <= 1599px) {\n  :root {\n    --ui-width-left: 264px;",
    );
    expect(css).toContain(
      "@media (width >= 1920px) {\n  :root {\n    --ui-width-left: 320px;",
    );
    expect(css).toContain(
      "@media (width <= 767px) {\n  :root {\n    --ui-size-heading-1: 28px;",
    );
  });

  it("R-S6 prints with the 12 light colours of the page and keeps the other colours of the mode", () => {
    const print = css.slice(css.indexOf("@media print"));
    expect(print.match(/--ui-color-/g)).toHaveLength(12);
    expect(print).toContain("--ui-color-bg: #fff;");
    expect(print).not.toContain("--ui-color-series-1");
  });

  it("R-S6 quotes a font name with a space and turns an alias into a variable", () => {
    expect(render(["JetBrains Mono", "monospace"])).toBe(
      '"JetBrains Mono", monospace',
    );
    expect(render("{size.font.step-0}")).toBe("var(--ui-size-font-step-0)");
    expect(cssName("color.on-bar")).toBe("--ui-color-on-bar");
    expect(render([0.25, 0.1, 0.25, 1], "cubicBezier")).toBe(
      "cubic-bezier(0.25, 0.1, 0.25, 1)",
    );
  });

  it("R-S6 stops the build when an alias points to no token", () => {
    expect(() => buildCss({ core: { a: { $value: "{b.c}" } } })).toThrow(
      "--ui-b-c",
    );
  });

  it("R-S6 writes tokens.css next to the source", () => {
    const dir = mkdtempSync(join(tmpdir(), "ui-tokens-"));
    writeFileSync(
      join(dir, "tokens.json"),
      JSON.stringify({ core: { gap: { $value: "4px" } } }),
    );
    writeCss(dir);
    expect(readFileSync(join(dir, "tokens.css"), "utf8")).toBe(
      ":root {\n  --ui-gap: 4px;\n}\n",
    );
  });
});

describe("token lint", () => {
  const defined = definedNames(tokens);

  it("R-S6 finds a variable that no token defines", () => {
    expect(
      unknownUses(
        "a { color: var(--ui-color-text); gap: var( --ui-gap-7) }",
        defined,
      ),
    ).toEqual(["--ui-gap-7"]);
  });

  it("R-S6 finds no unknown variable in the package", () => {
    expect(lintPackage(root)).toEqual([]);
  });

  it("R-S6 also checks the folders of the site that uses the package", () => {
    const dir = mkdtempSync(join(tmpdir(), "ui-site-"));
    writeFileSync(
      join(dir, "page.astro"),
      "<style>a { gap: var(--ui-gap-9) }</style>",
    );
    expect(lintPackage(root, [dir])).toEqual(["page.astro: --ui-gap-9"]);
  });

  it("R-S6 names the file of each unknown variable", () => {
    const dir = mkdtempSync(join(tmpdir(), "ui-lint-"));
    writeFileSync(join(dir, "x.css"), "a { color: var(--ui-nope) }");
    writeFileSync(join(dir, "x.test.ts"), "var(--ui-skipped)");
    expect(lintFiles(dir, defined)).toEqual(["x.css: --ui-nope"]);
  });
});
