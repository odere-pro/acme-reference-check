import { expect, test } from "@playwright/test";
import { eachPage } from "./pages";
import { tagsFor } from "./tags";

const WIDTHS = [1920, 1440, 375];

eachPage((path) => {
  test(
    `R-S6 each block has the full width of the main column: /${path}`,
    { tag: tagsFor(path) },
    async ({ page }) => {
      await page.goto(path);
      for (const width of WIDTHS) {
        await page.setViewportSize({ width, height: 900 });
        const blocks = page.locator(
          ".ui-markdown > :visible, .ui-markdown > .ui-section > :visible",
        );
        expect(await blocks.count()).toBeGreaterThan(0);
        const narrow = await blocks.evaluateAll((nodes) =>
          nodes
            .filter((node) => getComputedStyle(node).display !== "inline")
            .map((node) => {
              const parent = node.closest(".ui-markdown");
              const full = parent?.getBoundingClientRect().width ?? 0;
              const own = node.getBoundingClientRect().width;
              return {
                full,
                own,
                text: (node.textContent ?? "").trim().slice(0, 80),
              };
            })
            .filter(({ full, own }) => own < full - 1),
        );
        expect(narrow, `${width} px`).toEqual([]);
      }
    },
  );
});
