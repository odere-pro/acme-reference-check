import { expect, test } from "@playwright/test";
import { watch } from "./pages";
import { dsTag, tagsFor } from "./tags";

test(
  "R-S6 the T key switches the mode and the page keeps it after a reload",
  { tag: [...tagsFor("design/"), dsTag("ModeSwitch")] },
  async ({ page }) => {
    await page.goto("design/");
    const root = page.locator("html");
    const before = await root.getAttribute("data-theme");
    await page.keyboard.press("t");
    const after = await root.getAttribute("data-theme");
    expect(after).not.toBe(before);
    expect(["dark", "light"]).toContain(after);
    await page.reload();
    await expect(root).toHaveAttribute("data-theme", after ?? "");
  },
);

test(
  "R-S6 the mode button switches the mode and its label",
  { tag: [...tagsFor("design/"), dsTag("ModeSwitch")] },
  async ({ page }) => {
    await page.goto("design/");
    const button = page.locator("[data-ui-mode]").first();
    const label = await button.getAttribute("aria-label");
    await button.click();
    await expect(button).not.toHaveAttribute("aria-label", label ?? "");
  },
);

test(
  "R-S6 the T key does nothing in a text field",
  { tag: [...tagsFor("design/"), dsTag("ModeSwitch")] },
  async ({ page }) => {
    await page.goto("design/");
    const root = page.locator("html");
    const before = await root.getAttribute("data-theme");
    await page.evaluate(() => {
      const field = document.createElement("input");
      field.id = "e2e-field";
      document.body.append(field);
    });
    await page.locator("#e2e-field").press("t");
    expect(await root.getAttribute("data-theme")).toBe(before);
  },
);

test(
  "R-S6 a filter shows only the rows with its tag and counts them",
  { tag: [...tagsFor("design/patterns/filtered-table/"), dsTag("FilterBar")] },
  async ({ page }) => {
    await page.goto("design/patterns/filtered-table/");
    const bar = page.locator('[data-ui-filters][data-target="runs"]');
    const rows = page.locator("#runs tbody tr");
    await bar.getByRole("button", { name: "Fail" }).click();
    await expect(rows.and(page.locator(":visible"))).toHaveCount(1);
    await expect(bar.locator("output")).toHaveText("1 of 3 runs");
    await expect(bar.getByRole("button", { name: "Fail" })).toHaveAttribute(
      "aria-pressed",
      "true",
    );
    await bar.getByRole("button", { name: "All" }).click();
    await expect(bar.locator("output")).toHaveText("3 of 3 runs");
  },
);

test(
  "R-S6 Copy puts the code on the clipboard and says so",
  { tag: [...tagsFor("design/patterns/code-copy/"), dsTag("CopyButton")] },
  async ({ page, context }) => {
    const found = await watch(page);
    await page.clock.install({ time: new Date("2026-12-15T00:00:00Z") });
    await page.goto("design/patterns/code-copy/");
    await context.grantPermissions(["clipboard-read", "clipboard-write"]);
    const button = page.locator('[data-ui-copy][data-done="Copied"]');
    await button.click();
    await expect(button).toHaveText("Copied");
    expect(await page.evaluate(() => navigator.clipboard.readText())).toBe(
      "npm run build",
    );
    await page.clock.runFor(1500);
    await expect(button).toHaveText("Copy");
    expect(found.problems).toEqual([]);
  },
);
