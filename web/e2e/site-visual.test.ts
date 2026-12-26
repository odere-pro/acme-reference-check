import { readdirSync } from "node:fs";
import { join } from "node:path";
import { expect, test } from "@playwright/test";
import { MODES } from "./mode";
import { sitePages } from "./pages";
import { dsTag, tagsFor } from "./tags";
import {
  HEIGHT,
  isDesignShot,
  open,
  pageBox,
  PRINT_CAP,
  shotName,
  storedShots,
  WIDE,
} from "./visual";

const PRINT = ["", "docs/system-design/"];
const DIAGRAM_LIMIT = 0.001;
const DIAGRAMS = join(import.meta.dirname, "..", "..", "docs", "diagrams");
const diagrams = readdirSync(DIAGRAMS)
  .filter((file) => file.endsWith(".svg"))
  .map((file) => file.slice(0, -4));

const expected = [
  ...MODES.flatMap((mode) => [
    ...sitePages.map((path) => shotName(path, WIDE, mode)),
    ...diagrams.map((name) => shotName("", "figure", name, WIDE, mode)),
  ]),
  ...PRINT.map((path) => shotName(path, "print")),
];

test(
  "R-S4 the visual test has the home page, the docs pages and the 8 diagrams",
  { tag: tagsFor(...sitePages) },
  () => {
    expect(sitePages).toContain("");
    expect(sitePages).toContain("docs/system-design/");
    expect(diagrams).toHaveLength(8);
    expect(new Set(expected).size).toBe(expected.length);
  },
);

test(
  "R-S4 the snapshot folder has no baseline of a site page or a diagram that is gone",
  { tag: tagsFor(...sitePages) },
  () => {
    const known = new Set(expected);
    expect(
      storedShots().filter((name) => !isDesignShot(name) && !known.has(name)),
    ).toEqual([]);
  },
);

for (const mode of MODES) {
  for (const path of sitePages) {
    test(
      `R-S4 /${path} matches its visual baseline in ${mode} mode`,
      { tag: tagsFor(path) },
      async ({ page }, info) => {
        const found = await open(page, info, path, mode);
        await page.setViewportSize({ width: WIDE, height: HEIGHT });
        await page.waitForLoadState("networkidle");
        await expect.soft(page).toHaveScreenshot(shotName(path, WIDE, mode), {
          fullPage: true,
          clip: await pageBox(page, HEIGHT),
        });
        expect(found.problems).toEqual([]);
      },
    );
  }

  for (const name of diagrams) {
    test(
      `R-S4 the diagram ${name} matches its visual baseline in ${mode} mode`,
      { tag: [...tagsFor(""), dsTag("Figure")] },
      async ({ page }, info) => {
        await page.setViewportSize({ width: WIDE, height: HEIGHT });
        const found = await open(page, info, "", mode);
        await expect
          .soft(page.locator(`#figure-${name} svg`))
          .toHaveScreenshot(shotName("", "figure", name, WIDE, mode), {
            maxDiffPixelRatio: DIAGRAM_LIMIT,
          });
        expect(found.problems).toEqual([]);
      },
    );
  }
}

for (const path of PRINT) {
  test(
    `R-S4 /${path} matches its visual baseline in the print view`,
    { tag: tagsFor(path) },
    async ({ page }, info) => {
      await page.setViewportSize({ width: WIDE, height: HEIGHT });
      await page.emulateMedia({ media: "print" });
      const found = await open(page, info, path, "light");
      await expect.soft(page).toHaveScreenshot(shotName(path, "print"), {
        fullPage: true,
        clip: await pageBox(page, PRINT_CAP),
      });
      expect(found.problems).toEqual([]);
    },
  );
}
