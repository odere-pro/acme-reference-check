import { expect, test } from "@playwright/test";
import { watch } from "./pages";
import { dsTag, tagsFor } from "./tags";

for (const path of ["design/", ""]) {
  test(
    `R-S6 /${path} opens the theme panel on D and changes a token live with no CSP or Trusted Types violation`,
    { tag: tagsFor(path) },
    async ({ page }) => {
      const found = await watch(page);
      const loaded: string[] = [];
      page.on("request", (request) => {
        if (request.url().includes("theme-panel")) loaded.push(request.url());
      });
      await page.goto(path);
      await page.waitForLoadState("networkidle");
      const panel = page.getByRole("dialog", { name: "Theme panel" });
      await expect(panel).toHaveCount(0);
      expect(loaded).toEqual([]);
      await page.keyboard.press("d");
      await expect(panel).toBeVisible();
      expect(
        loaded.some((url) => url.endsWith("/design/theme-panel.json")),
      ).toBe(true);
      const surface = panel.getByLabel("--ui-color-surface", { exact: true });
      await expect(surface).toHaveValue("#ffffff");
      await surface.fill("#123456");
      await expect(page.locator("main").first()).toHaveCSS(
        "background-color",
        "rgb(18, 52, 86)",
      );
      await expect(panel.getByRole("status")).toContainText("on surface");
      await panel.getByLabel("--ui-space-3", { exact: true }).fill("30px");
      await expect(page.locator("main h1").first()).toHaveCSS(
        "margin-bottom",
        "30px",
      );
      await page.keyboard.press("Escape");
      await expect(panel).toHaveCount(0);
      expect(found.problems).toEqual([]);
    },
  );
}

test(
  "R-S6 the #design hash opens the theme panel",
  { tag: tagsFor("design/") },
  async ({ page }) => {
    const found = await watch(page);
    await page.goto("design/#design");
    await expect(
      page.getByRole("dialog", { name: "Theme panel" }),
    ).toBeVisible();
    expect(found.problems).toEqual([]);
  },
);

test(
  "R-S6 the mode switch closes the theme panel and removes the colour changes",
  { tag: [...tagsFor("design/"), dsTag("ModeSwitch")] },
  async ({ page }) => {
    await page.goto("design/#design");
    const panel = page.getByRole("dialog", { name: "Theme panel" });
    await panel
      .getByLabel("--ui-color-surface", { exact: true })
      .fill("#123456");
    await page.locator("[data-ui-mode]").first().click();
    await expect(panel).toHaveCount(0);
    await expect(page.locator("main").first()).not.toHaveCSS(
      "background-color",
      "rgb(18, 52, 86)",
    );
  },
);

test(
  "R-S6 the Save button gives tokens.json as a download when no ds serve runs",
  { tag: tagsFor("design/") },
  async ({ page }) => {
    const found = await watch(page);
    await page.goto("design/#design");
    const panel = page.getByRole("dialog", { name: "Theme panel" });
    await panel.getByLabel("--ui-space-3", { exact: true }).fill("30px");
    const file = page.waitForEvent("download");
    await panel.getByRole("button", { name: "Save tokens" }).click();
    const saved = await file;
    expect(saved.suggestedFilename()).toBe("tokens.json");
    await expect(panel.getByRole("status")).toContainText(
      "Downloaded tokens.json",
    );
    expect(found.problems).toEqual([
      { code: "http-404", detail: "/__ds/events" },
      {
        code: "console-error",
        detail:
          "Failed to load resource: the server responded with a status of 404 (Not Found)",
      },
    ]);
  },
);
