import { expect, test } from "@playwright/test";
import { modeSwitch } from "./mode";
import { eachPage } from "./pages";
import { tagsFor } from "./tags";
import { watch } from "./watch";

eachPage((path) => {
  test(
    `R-S5 /${path} loads with no CSP or Trusted Types violation and no outside host`,
    { tag: tagsFor(path) },
    async ({ page }) => {
      const found = await watch(page);
      await page.goto(path);
      await page.waitForLoadState("networkidle");
      for (const button of await modeSwitch(page).all()) await button.click();
      for (const button of await page
        .locator("button[aria-pressed]:visible")
        .all())
        await button.click();
      expect(found.problems).toEqual([]);
    },
  );
});
