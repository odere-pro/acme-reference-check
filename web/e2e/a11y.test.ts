import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";
import { eachPage } from "./pages";

const TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"];
const BLOCKING = new Set(["serious", "critical"]);

for (const mode of ["dark", "light"] as const) {
  eachPage((path) => {
    test(`R-S6 /${path} has no serious or critical WCAG 2.2 AA issue in ${mode} mode`, async ({
      page,
    }) => {
      await page.addInitScript((m) => localStorage.setItem("theme", m), mode);
      await page.goto(path);
      await expect(page.locator("html")).toHaveAttribute("data-theme", mode);
      const result = await new AxeBuilder({ page }).withTags(TAGS).analyze();
      const issues = result.violations
        .filter((v) => BLOCKING.has(v.impact ?? ""))
        .map((v) => `${v.id}: ${v.nodes.map((n) => n.target).join(", ")}`);
      expect(issues).toEqual([]);
    });
  });
}
