import { expect, test } from "@playwright/test";
import { watch } from "../e2e/pages";
import {
  LIMIT,
  MODES,
  OLD,
  WIDTHS,
  differ,
  facts,
  missing,
  open,
} from "./pages";

test("R-S4 the home page has each heading, table row and number of the old page", async ({
  browser,
  page,
}) => {
  const old = await browser.newPage();
  await open(old, OLD, 1280, "dark");
  const before = await facts(old);
  const found = await watch(page);
  await open(page, "", 1280, "dark");
  const after = await facts(page);
  await old.close();
  expect(after.text).not.toContain("{{");
  expect(found.problems).toEqual([]);
  expect(before.headings.length).toBeGreaterThan(0);
  expect(missing(before.headings, after.headings)).toEqual([]);
  expect(missing(before.rows, after.rows)).toEqual([]);
  expect(missing(before.numbers, after.numbers)).toEqual([]);
});

for (const width of WIDTHS)
  for (const mode of MODES)
    test(`R-S4 the first screen of the home page differs from the old page by 1% or less at ${width} px in ${mode} mode`, async ({
      browser,
      page,
    }, info) => {
      const old = await browser.newPage();
      await open(old, OLD, width, mode);
      await open(page, "", width, mode);
      await expect(page.locator("html")).toHaveAttribute("data-theme", mode);
      await expect(old.locator("html")).toHaveAttribute("data-theme", mode);
      const options = { animations: "disabled", caret: "hide" } as const;
      const before = await old.screenshot(options);
      const after = await page.screenshot(options);
      await old.goto("about:blank");
      const ratio = await differ(old, before, after);
      await old.close();
      info.annotations.push({ type: "diff", description: ratio.toFixed(4) });
      expect(ratio).toBeLessThanOrEqual(LIMIT);
    });

test("R-S4 the home page keeps the masked FHIR bundle of each case and the restored heading ids", async ({
  page,
}) => {
  const found = await watch(page);
  await open(page, "", 1280, "dark");
  const notes = page.locator("template[id^='note-case-']");
  const count = await notes.count();
  expect(count).toBeGreaterThan(0);
  const bundles = await notes.evaluateAll(
    (templates) =>
      templates.filter(
        (template) =>
          template instanceof HTMLTemplateElement &&
          template.content
            .querySelector("pre.bundle")
            ?.textContent?.includes("[PNR-1]"),
      ).length,
  );
  expect(bundles).toBe(count);
  for (const id of ["models-that-do-not-pass", "why-each-pattern"])
    await expect(page.locator(`main h3#${id}`)).toHaveCount(1);
  expect(found.problems).toEqual([]);
});

for (const width of WIDTHS)
  test(`R-S4 the mode switch of the home page is inside a 900 px viewport at ${width} px`, async ({
    page,
  }) => {
    await open(page, "", width, "dark");
    const box = await page
      .locator("aside.side")
      .getByRole("button", { name: /mode/ })
      .boundingBox();
    expect(box).not.toBeNull();
    expect((box?.y ?? 900) + (box?.height ?? 0)).toBeLessThanOrEqual(900);
  });
