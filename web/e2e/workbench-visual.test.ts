import { existsSync, readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { expect, type Page, type TestInfo, test } from "@playwright/test";
import { DIST, pages } from "./pages";

const MODES = ["dark", "light"] as const;
const WIDTHS = [375, 768, 1280] as const;
const HEIGHT = 800;
const DESIGN_CAP = 2400;
const STATES = ["hover", "focus"] as const;
const FOCUSABLE = "a[href], button, input, select, textarea";
const PRINT = ["design/foundations/print/", "", "docs/system-design/"];
const SNAPSHOTS = join(import.meta.dirname, "__snapshots__");
const REASON =
  "The visual baselines come from Linux CI only, because the font rendering of macOS and Windows differs";

type Component = { name: string; fixtures: { page: string }[] };

const data = JSON.parse(
  readFileSync(join(DIST, "design", "workbench.json"), "utf8"),
) as { pages: string[]; components: Component[] };

const designPages = data.pages.map((path) => `design/${path}`);
const sitePages = pages.filter((path) => !path.startsWith("design/"));

const mainHtml = (path: string) =>
  /<main[\s>][\s\S]*<\/main>/.exec(
    readFileSync(join(DIST, path, "index.html"), "utf8"),
  )?.[0] ?? "";

const interactive = data.components.filter((component) =>
  /<(a|button|input|select|textarea)[\s>]/.test(
    mainHtml(`design/${component.fixtures[0]?.page ?? ""}`),
  ),
);

const shotName = (path: string, ...parts: (string | number)[]) =>
  `${[...path.split("/").filter(Boolean), ...parts].join("-") || "home"}.png`;

const allPages = [...designPages, ...sitePages];
const expected = [
  ...MODES.flatMap((mode) => [
    ...allPages.flatMap((path) =>
      WIDTHS.map((width) => shotName(path, width, mode)),
    ),
    ...interactive.flatMap((component) =>
      STATES.map((state) =>
        shotName(`design/${component.fixtures[0]?.page ?? ""}`, state, mode),
      ),
    ),
  ]),
  ...PRINT.map((path) => shotName(path, "print")),
];

async function open(
  page: Page,
  info: TestInfo,
  path: string,
  mode: string,
): Promise<void> {
  info.skip(process.platform !== "linux", REASON);
  await page.addInitScript((m) => localStorage.setItem("theme", m), mode);
  const response = await page.goto(path);
  expect(response?.status()).toBe(200);
  await expect(page.locator("html")).toHaveAttribute("data-theme", mode);
  await page.waitForLoadState("networkidle");
  await page.evaluate(() => document.fonts.ready);
}

async function shoot(page: Page, name: string, cap: number): Promise<void> {
  const width = page.viewportSize()?.width ?? 0;
  const height = await page.evaluate(
    () => document.documentElement.scrollHeight,
  );
  await expect.soft(page).toHaveScreenshot(name, {
    fullPage: true,
    clip: { x: 0, y: 0, width, height: Math.min(height, cap) },
  });
}

test("R-S6 the visual test has design pages, site pages and interactive components", () => {
  expect(designPages.length).toBeGreaterThan(1);
  expect(sitePages).toContain("");
  expect(interactive.length).toBeGreaterThan(0);
  expect(new Set(expected).size).toBe(expected.length);
});

test("R-S6 the snapshot folder has no baseline of a page that is gone", () => {
  const stored = existsSync(SNAPSHOTS) ? readdirSync(SNAPSHOTS) : [];
  const known = new Set(expected);
  expect(stored.filter((name) => !known.has(name))).toEqual([]);
});

for (const mode of MODES) {
  for (const path of allPages) {
    const cap = path.startsWith("design/") ? DESIGN_CAP : HEIGHT;
    test(`R-S6 /${path} matches its visual baselines at each width in ${mode} mode`, async ({
      page,
    }, info) => {
      await open(page, info, path, mode);
      for (const width of WIDTHS) {
        await page.setViewportSize({ width, height: HEIGHT });
        await shoot(page, shotName(path, width, mode), cap);
      }
    });
  }

  for (const component of interactive) {
    const path = `design/${component.fixtures[0]?.page ?? ""}`;
    for (const state of STATES) {
      test(`R-S6 ${component.name} matches its visual baseline in the ${state} state in ${mode} mode`, async ({
        page,
      }, info) => {
        await page.setViewportSize({ width: 1280, height: HEIGHT });
        await open(page, info, path, mode);
        const target = page.locator("main").locator(FOCUSABLE).first();
        if (state === "hover") await target.hover();
        else {
          await page.keyboard.press("Tab");
          await expect(target).toBeFocused();
        }
        await expect(page).toHaveScreenshot(shotName(path, state, mode));
      });
    }
  }
}

for (const path of PRINT) {
  test(`R-S6 /${path} matches its visual baseline in the print view`, async ({
    page,
  }, info) => {
    await page.setViewportSize({ width: 1280, height: HEIGHT });
    await page.emulateMedia({ media: "print" });
    await open(page, info, path, "light");
    await shoot(page, shotName(path, "print"), DESIGN_CAP);
  });
}
