import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";

const dir = import.meta.dirname;
const read = (name: string) => readFileSync(join(dir, name), "utf8");
const PARTS = ["fonts.css", "base.css", "type.css", "code.css", "print.css"];

describe("theme", () => {
  it("R-S6 loads the tokens first and then each part of the theme", () => {
    const imports = [
      ...read("theme.css").matchAll(/@import url\("([^"]+)"\);/g),
    ].map((m) => m[1]);
    expect(imports).toEqual([
      "../tokens/tokens.css",
      ...PARTS.map((name) => `./${name}`),
    ]);
  });

  it("R-S6 loads each font from a local file and keeps the licence next to the fonts", () => {
    const urls = [...read("fonts.css").matchAll(/url\("\.\/([^"]+)"\)/g)].map(
      (m) => m[1] ?? "",
    );
    expect(urls).toHaveLength(2);
    urls.forEach((url) => expect(existsSync(join(dir, url))).toBe(true));
    expect(read("fonts/OFL.txt")).toContain(
      "SIL Open Font License, Version 1.1",
    );
  });

  it.each(PARTS)("R-S6 %s holds no colour outside the tokens", (name) => {
    expect(read(name)).not.toMatch(/#[0-9a-f]{3,8}\b|rgba?\(|hsla?\(/i);
  });

  it("R-S6 maps the classes of the code highlighter to the series colours", () => {
    const code = read("code.css");
    ["cmd", "flag", "string", "var", "op", "comment"].forEach((name) =>
      expect(code).toContain(`.tok-${name}`),
    );
    expect(code).toContain("var(--ui-color-terminal-bg)");
  });

  it("R-S6 prints on one column with no frame padding", () => {
    expect(read("print.css")).toMatch(
      /@media print \{\s+body \{\s+display: block;/,
    );
  });
});
