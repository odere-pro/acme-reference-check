import { expect, test } from "@playwright/test";
import { eachPage } from "./pages";
import { tagsFor } from "./tags";

const SHORT_LINK = 14;
const WIDTHS = [1440, 768, 375];

eachPage((path) => {
  test(
    `R-S4 a short link in a table stays on one line: /${path}`,
    { tag: tagsFor(path) },
    async ({ page }) => {
      await page.goto(path);
      for (const width of WIDTHS) {
        await page.setViewportSize({ width, height: 900 });
        const broken = await page.locator(".ui-table td a").evaluateAll(
          (links, limit) =>
            links
              .filter((link) => (link.textContent ?? "").length <= limit)
              .filter((link) => link.getClientRects().length > 1)
              .map((link) => link.textContent),
          SHORT_LINK,
        );
        expect(broken, `${width} px`).toEqual([]);
      }
    },
  );
});

test(
  "R-S4 a column of short cells takes only the width of its text",
  { tag: tagsFor("docs/system-design/") },
  async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto("docs/system-design/");
    const field = page.getByRole("columnheader", { name: "Field" }).first();
    expect((await field.boundingBox())?.width).toBeLessThan(120);
  },
);
