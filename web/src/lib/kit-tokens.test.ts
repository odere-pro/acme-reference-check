import { readdirSync, readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { join } from "node:path";
import { describe, expect, it } from "vitest";

const SRC = join(import.meta.dirname, "..");
const fromSite = createRequire(import.meta.url);
const theme = fromSite.resolve("@odere-pro/ui-components-kit-css/theme.css");
const tokens = readFileSync(
  createRequire(theme).resolve(
    "@odere-pro/ui-components-kit-tokens/tokens.css",
  ),
  "utf8",
);
const known = new Set(
  [...tokens.matchAll(/^\s*(--ui-[\w-]+):/gm)].map(([, name]) => name),
);
const used = readdirSync(SRC, { recursive: true, encoding: "utf8" })
  .filter((file) => /\.(astro|css)$/.test(file))
  .flatMap((file) =>
    [
      ...readFileSync(join(SRC, file), "utf8").matchAll(/var\((--ui-[\w-]+)/g),
    ].map(([, name]) => ({ file, name })),
  );

describe("the tokens of the kit", () => {
  it("R-S6 has each token that a style of the site uses", () => {
    expect(used.length).toBeGreaterThan(0);
    expect(used.filter(({ name }) => !known.has(name))).toEqual([]);
  });
});
