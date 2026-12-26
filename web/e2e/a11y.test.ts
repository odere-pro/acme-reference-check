import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";
import { expectMode, MODES, saveMode } from "./mode";
import { eachPage } from "./pages";
import { tagsFor } from "./tags";
import { TAGS } from "./watch";

const BLOCKING = new Set(["serious", "critical"]);

for (const mode of MODES) {
  eachPage((path) => {
    test(
      `R-S6 /${path} has no serious or critical WCAG 2.2 AA issue in ${mode} mode`,
      { tag: tagsFor(path) },
      async ({ page }) => {
        await saveMode(page, mode);
        await page.goto(path);
        await expectMode(page, mode);
        const result = await new AxeBuilder({ page }).withTags(TAGS).analyze();
        const issues = result.violations
          .filter((v) => BLOCKING.has(v.impact ?? ""))
          .map((v) => `${v.id}: ${v.nodes.map((n) => n.target).join(", ")}`);
        expect(issues).toEqual([]);
      },
    );
  });
}
