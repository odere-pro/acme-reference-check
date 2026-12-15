import { expect, test } from "@playwright/test";
import { watch } from "./pages";
import { tagsFor } from "./tags";

test(
  "R-S4 the home page loads with its title, the CSP meta tag and the mode script",
  { tag: tagsFor("") },
  async ({ page }) => {
    const found = await watch(page);
    const response = await page.goto("");
    expect(response?.status()).toBe(200);
    await expect(page).toHaveTitle("Referral completeness check");
    await expect(
      page.locator('head meta[http-equiv="Content-Security-Policy"]'),
    ).toHaveAttribute("content", /require-trusted-types-for 'script'/);
    await expect(page.locator("html")).toHaveClass(/\bjs\b/);
    await expect(page.locator("main")).toHaveCount(1);
    expect(found.problems).toEqual([]);
  },
);
