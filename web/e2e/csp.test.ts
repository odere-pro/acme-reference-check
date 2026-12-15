import { expect, test } from "@playwright/test";
import { eachPage, watch } from "./pages";
import { tagsFor } from "./tags";

eachPage((path) => {
  test(
    `R-S5 /${path} loads with no CSP or Trusted Types violation and no outside host`,
    { tag: tagsFor(path) },
    async ({ page }) => {
      const found = await watch(page);
      await page.goto(path);
      await page.waitForLoadState("networkidle");
      await page.keyboard.press("t");
      for (const button of await page.locator("[data-value]").all())
        await button.click();
      expect(found.problems).toEqual([]);
    },
  );
});
