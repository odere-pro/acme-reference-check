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

  test(
    `R-S4 each short table cell is on one line: /${path}`,
    { tag: tagsFor(path) },
    async ({ page }) => {
      await page.goto(path);
      for (const width of WIDTHS) {
        await page.setViewportSize({ width, height: 900 });
        const broken = await page
          .locator(".ui-table tbody :is(td, th):visible")
          .evaluateAll((cells) =>
            cells
              .filter((cell) => {
                const range = document.createRange();
                const text = cell.querySelector("pre > code") ?? cell;
                range.selectNodeContents(text);
                const line = parseFloat(getComputedStyle(text).lineHeight);
                const size = (cell.textContent ?? "").trim().length;
                const height = range.getBoundingClientRect().height;
                return size > 0 && size <= 32 && height > 1.6 * line;
              })
              .map((cell) => (cell.textContent ?? "").trim()),
          );
        expect(broken, `${width} px`).toEqual([]);
      }
    },
  );

  test(
    `R-S4 each long table cell has a readable width: /${path}`,
    { tag: tagsFor(path) },
    async ({ page }) => {
      await page.goto(path);
      for (const width of WIDTHS) {
        await page.setViewportSize({ width, height: 900 });
        const squeezed = await page
          .locator(".ui-table tbody td:visible")
          .evaluateAll((cells) =>
            cells
              .filter(
                (cell) =>
                  (cell.textContent ?? "").trim().length > 32 &&
                  cell.getBoundingClientRect().width < 200,
              )
              .map((cell) => (cell.textContent ?? "").trim()),
          );
        expect(squeezed, `${width} px`).toEqual([]);
      }
    },
  );
});
