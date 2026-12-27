import { expect, test } from "@playwright/test";
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { expectMode, saveMode } from "./mode";
import { tagsFor } from "./tags";

const FOLDER = join(import.meta.dirname, "..", "..", "docs", "diagrams");
const files = readdirSync(FOLDER).filter((file) => file.endsWith(".svg"));
const rgb = (hex: string): string => {
  const [r, g, b] = [1, 3, 5].map((at) => parseInt(hex.slice(at, at + 2), 16));
  return `rgb(${r}, ${g}, ${b})`;
};
const light = new Set(
  files.flatMap((file) =>
    [
      ...readFileSync(join(FOLDER, file), "utf8").matchAll(
        /\b(?:fill|stroke)="(#[0-9a-fA-F]{6})"/g,
      ),
    ].map(([, hex]) => rgb(hex ?? "")),
  ),
);
const DOCS = join(FOLDER, "..");
const pages = [
  "",
  ...readdirSync(DOCS)
    .filter((file) => file.endsWith(".md"))
    .filter((file) =>
      readFileSync(join(DOCS, file), "utf8").includes("](diagrams/"),
    )
    .map((file) => `docs/${file.slice(0, -3)}/`),
];

test(
  "R-S4 the check covers the docs pages with diagrams",
  { tag: tagsFor(...pages) },
  () => {
    expect(pages).toContain("docs/system-design/");
  },
);

test(
  "R-S4 the home page shows each diagram of docs/diagrams",
  { tag: tagsFor("") },
  async ({ page }) => {
    await page.goto("");
    for (const file of files)
      await expect(
        page.locator(`#figure-${file.slice(0, -4)} svg`).first(),
      ).toBeAttached();
  },
);

test(
  "R-S4 the home page shows each diagram one time, and each link to a figure has its figure",
  { tag: tagsFor("") },
  async ({ page }) => {
    await page.goto("");
    await expect(page.locator('[id^="figure-"]')).toHaveCount(files.length);
    const links = page.locator('a[href^="#figure-"]');
    expect(await links.count()).toBeGreaterThan(0);
    const missing = await links.evaluateAll((nodes) =>
      nodes
        .map((node) => node.getAttribute("href") ?? "")
        .filter((href) => document.getElementById(href.slice(1)) === null),
    );
    expect(missing).toEqual([]);
  },
);

for (const path of pages) {
  test(
    `R-S4 /${path} draws each diagram with no light colour in dark mode`,
    { tag: tagsFor(path) },
    async ({ page }) => {
      await saveMode(page, "dark");
      await page.goto(path);
      await expectMode(page, "dark");
      await expect(page.locator('img[src*="diagrams"]')).toHaveCount(0);
      const svgs = page.locator('[id^="figure-"] svg');
      expect(await svgs.count()).toBeGreaterThan(0);
      const colours = await svgs.evaluateAll((roots) =>
        roots.flatMap((root) =>
          [root, ...root.querySelectorAll("*")].flatMap((node) => {
            const style = getComputedStyle(node);
            return [style.fill, style.stroke];
          }),
        ),
      );
      expect([...new Set(colours)].filter((c) => light.has(c))).toEqual([]);
    },
  );
}
