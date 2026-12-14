import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { expect, test } from "@playwright/test";
import { axe } from "../packages/ui/cli/probe.ts";
import { DIST, watch } from "./pages";
import { tagsFor } from "./tags";

const MODES = ["dark", "light"] as const;
const ARIA = join(import.meta.dirname, "aria");

const data = JSON.parse(
  readFileSync(join(DIST, "design", "workbench.json"), "utf8"),
) as { pages: string[] };

const ariaName = (path: string, mode: string) =>
  `${["design", ...path.split("/").filter(Boolean)].join("-")}-${mode}.yml`;

test(
  "R-S6 the gate has one stored tree file for each design page in each mode, and no other file",
  { tag: tagsFor(...data.pages.map((path) => `design/${path}`)) },
  () => {
    expect(data.pages.length).toBeGreaterThan(1);
    const names = data.pages.flatMap((path) =>
      MODES.map((mode) => ariaName(path, mode)),
    );
    expect(new Set(names).size).toBe(names.length);
    expect(readdirSync(ARIA).sort()).toEqual(names.sort());
  },
);

for (const mode of MODES) {
  for (const path of data.pages) {
    test(
      `R-S6 /design/${path} passes axe, the CSP and its stored accessible tree in ${mode} mode`,
      { tag: tagsFor(`design/${path}`) },
      async ({ page }) => {
        const found = await watch(page);
        await page.addInitScript((m) => localStorage.setItem("theme", m), mode);
        const response = await page.goto(`design/${path}`);
        expect(response?.status()).toBe(200);
        await expect(page.locator("html")).toHaveAttribute("data-theme", mode);
        await page.waitForLoadState("networkidle");
        expect(await axe(page)).toEqual([]);
        const main = page.locator("main");
        const root = (await main.count()) === 1 ? main : page.locator("body");
        expect(`${await root.ariaSnapshot()}\n`).toMatchSnapshot(
          ariaName(path, mode),
        );
        expect(found.problems).toEqual([]);
      },
    );
  }
}
