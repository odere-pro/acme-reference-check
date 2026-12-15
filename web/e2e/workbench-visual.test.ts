import { existsSync, readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { expect, type Page, type TestInfo, test } from "@playwright/test";
import { DIST, pages, type Watch, watch } from "./pages";
import { dsTag, tagsFor } from "./tags";

const MODES = ["dark", "light"] as const;
const WIDTHS = [375, 768, 1280] as const;
const WIDE = 1280;
const HEIGHT = 800;
const DESIGN_CAP = 2400;
const STATES = ["hover", "focus"] as const;
const FOCUSABLE = "a[href], button, input, select, textarea";
const PRINT = ["design/foundations/print/", "", "docs/system-design/"];
const MARGIN = 16;
const SNAPSHOTS = join(import.meta.dirname, "__snapshots__");
const REASON =
  "The visual baselines come from Linux CI only, because the font rendering of each machine differs";

type Component = { name: string; fixtures: { page: string }[] };
type Clip = { x: number; y: number; width: number; height: number };

if (!existsSync(join(DIST, "design", "workbench.json")))
  throw new Error("dist has no design/workbench.json: build first");

const data = JSON.parse(
  readFileSync(join(DIST, "design", "workbench.json"), "utf8"),
) as { pages: string[]; components: Component[] };

const designPages = data.pages.map((path) => `design/${path}`);
const sitePages = pages.filter((path) => !path.startsWith("design/"));

const fixturePages = new Set(
  data.components.flatMap((component) =>
    component.fixtures.map((fixture) => `design/${fixture.page}`),
  ),
);

const widths = (path: string): readonly number[] =>
  fixturePages.has(path) ? WIDTHS : [WIDE];

const mainHtml = (path: string) =>
  /<main[\s>][\s\S]*<\/main>/.exec(
    readFileSync(join(DIST, path, "index.html"), "utf8"),
  )?.[0] ?? "";

const interactive = data.components.filter((component) =>
  /<(a|button|input|select|textarea)[\s>]/.test(
    mainHtml(`design/${component.fixtures[0]?.page ?? ""}`),
  ),
);

const shotName = (path: string, ...parts: (string | number)[]) => {
  const names = path.split("/").filter(Boolean);
  return `${[...(names.length > 0 ? names : ["home"]), ...parts].join("-")}.png`;
};

const allPages = [...designPages, ...sitePages];
const expected = [
  ...MODES.flatMap((mode) => [
    ...allPages.flatMap((path) =>
      widths(path).map((width) => shotName(path, width, mode)),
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
): Promise<Watch> {
  info.skip(process.platform !== "linux" || !process.env["CI"], REASON);
  const found = await watch(page);
  await page.addInitScript((m) => localStorage.setItem("theme", m), mode);
  const response = await page.goto(path);
  expect(response?.status()).toBe(200);
  await expect(page.locator("html")).toHaveAttribute("data-theme", mode);
  await page.waitForLoadState("networkidle");
  await page.evaluate(() => document.fonts.ready);
  return found;
}

const contentBox = (page: Page): Promise<Clip | null> =>
  page.evaluate((margin) => {
    const boxes = [...document.querySelectorAll("main *")]
      .map((node) => node.getBoundingClientRect())
      .filter((box) => box.width > 0 && box.height > 0);
    if (boxes.length === 0) return null;
    const left = Math.max(0, Math.min(...boxes.map((b) => b.left)) - margin);
    const top = Math.max(0, Math.min(...boxes.map((b) => b.top)) - margin);
    const right = Math.max(...boxes.map((b) => b.right)) + margin;
    const bottom = Math.max(...boxes.map((b) => b.bottom)) + margin;
    const width = document.documentElement.scrollWidth;
    return {
      x: left + window.scrollX,
      y: top + window.scrollY,
      width: Math.min(right, width) - left,
      height: bottom - top,
    };
  }, MARGIN);

async function pageBox(page: Page, cap: number): Promise<Clip> {
  const width = page.viewportSize()?.width ?? 0;
  const height = await page.evaluate(
    () => document.documentElement.scrollHeight,
  );
  return { x: 0, y: 0, width, height: Math.min(height, cap) };
}

async function shoot(page: Page, name: string, path: string, cap: number) {
  const clip =
    (fixturePages.has(path) ? await contentBox(page) : null) ??
    (await pageBox(page, cap));
  await expect.soft(page).toHaveScreenshot(name, { fullPage: true, clip });
}

test(
  "R-S6 the visual test has design pages, site pages and interactive components",
  { tag: tagsFor(...allPages) },
  () => {
    expect(designPages.length).toBeGreaterThan(1);
    expect(sitePages).toContain("");
    expect(interactive.length).toBeGreaterThan(0);
    expect(new Set(expected).size).toBe(expected.length);
  },
);

test(
  "R-S6 the snapshot folder has no baseline of a page that is gone",
  { tag: tagsFor(...allPages) },
  () => {
    const stored = existsSync(SNAPSHOTS)
      ? readdirSync(SNAPSHOTS).filter((name) => name.endsWith(".png"))
      : [];
    const known = new Set(expected);
    expect(stored.filter((name) => !known.has(name))).toEqual([]);
  },
);

for (const mode of MODES) {
  for (const path of allPages) {
    const cap = path.startsWith("design/") ? DESIGN_CAP : HEIGHT;
    test(
      `R-S6 /${path} matches its visual baselines at each width in ${mode} mode`,
      { tag: tagsFor(path) },
      async ({ page }, info) => {
        const found = await open(page, info, path, mode);
        for (const width of widths(path)) {
          await page.setViewportSize({ width, height: HEIGHT });
          await page.waitForLoadState("networkidle");
          await shoot(page, shotName(path, width, mode), path, cap);
        }
        expect(found.problems).toEqual([]);
      },
    );
  }

  for (const component of interactive) {
    const path = `design/${component.fixtures[0]?.page ?? ""}`;
    for (const state of STATES) {
      test(
        `R-S6 ${component.name} matches its visual baseline in the ${state} state in ${mode} mode`,
        { tag: [...tagsFor(path), dsTag(component.name)] },
        async ({ page }, info) => {
          await page.setViewportSize({ width: WIDE, height: HEIGHT });
          const found = await open(page, info, path, mode);
          const target = page.locator("main").locator(FOCUSABLE).first();
          if (state === "hover") await target.hover();
          else {
            await page.keyboard.press("Tab");
            await expect(target).toBeFocused();
          }
          await shoot(page, shotName(path, state, mode), path, HEIGHT);
          expect(found.problems).toEqual([]);
        },
      );
    }
  }
}

for (const path of PRINT) {
  test(
    `R-S6 /${path} matches its visual baseline in the print view`,
    { tag: tagsFor(path) },
    async ({ page }, info) => {
      await page.setViewportSize({ width: WIDE, height: HEIGHT });
      await page.emulateMedia({ media: "print" });
      const found = await open(page, info, path, "light");
      await shoot(page, shotName(path, "print"), path, DESIGN_CAP);
      expect(found.problems).toEqual([]);
    },
  );
}
