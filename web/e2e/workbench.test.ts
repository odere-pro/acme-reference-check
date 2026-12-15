import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";
import { DIST, watch } from "./pages";

const TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"];
const MODES = ["dark", "light"] as const;
const ARIA = join(import.meta.dirname, "aria");

const data = JSON.parse(
  readFileSync(join(DIST, "design", "workbench.json"), "utf8"),
) as { pages: string[] };

const ariaName = (path: string, mode: string) =>
  `${["design", ...path.split("/").filter(Boolean)].join("-")}-${mode}.aria.yml`;

test("R-S6 the gate has one stored tree file for each design page in each mode, and no other file", () => {
  expect(data.pages.length).toBeGreaterThan(1);
  const names = data.pages.flatMap((path) =>
    MODES.map((mode) => ariaName(path, mode)),
  );
  expect(new Set(names).size).toBe(names.length);
  expect(readdirSync(ARIA).sort()).toEqual(names.sort());
});

for (const mode of MODES) {
  for (const path of data.pages) {
    test(`R-S6 /design/${path} passes axe, the CSP and its stored accessible tree in ${mode} mode`, async ({
      page,
    }) => {
      const found = await watch(page);
      await page.addInitScript((m) => localStorage.setItem("theme", m), mode);
      const response = await page.goto(`design/${path}`);
      expect(response?.status()).toBe(200);
      await expect(page.locator("html")).toHaveAttribute("data-theme", mode);
      await page.waitForLoadState("networkidle");
      const result = await new AxeBuilder({ page }).withTags(TAGS).analyze();
      expect(result.violations.map((v) => `${v.id}: ${v.impact}`)).toEqual([]);
      expect(
        result.incomplete.filter((v) => v.id === "color-contrast").length,
      ).toBe(0);
      const main = page.locator("main");
      const root = (await main.count()) === 1 ? main : page.locator("body");
      expect(`${await root.ariaSnapshot()}\n`).toMatchSnapshot(
        ariaName(path, mode),
      );
      expect(found.problems).toEqual([]);
    });
  }
}
