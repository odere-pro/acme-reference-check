import { expect, test } from "@playwright/test";
import { CSP } from "../src/lib/csp";
import { pages } from "./pages";
import { tagsFor } from "./tags";

const design = pages.filter((path) => path.startsWith("design/"));

const linked = [
  "design/",
  "design/layouts/frame/",
  ...pages.filter((path) => path.startsWith("design/guidelines/")),
  "design/site/",
  "design/changes/",
  "design/components/badge/",
];

const built = (url: string) =>
  new URL(url).pathname.replace(/^\/acme-reference-check\//, "");

test(
  "R-S6 each design page has the CSP meta of the site",
  { tag: tagsFor(...design) },
  async ({ page }) => {
    expect(design.length).toBeGreaterThan(1);
    for (const path of design) {
      await page.goto(path);
      await expect(
        page.locator('head meta[http-equiv="Content-Security-Policy"]'),
        path,
      ).toHaveAttribute("content", CSP);
    }
  },
);

test(
  "R-S6 the site serves design/workbench.json",
  { tag: tagsFor("design/") },
  async ({ request }) => {
    const response = await request.get("design/workbench.json");
    expect(response.status()).toBe(200);
    const data = (await response.json()) as { pages: string[] };
    expect(data.pages).toEqual(
      expect.arrayContaining(["", "patterns/filtered-table/"]),
    );
  },
);

test(
  "R-S6 each design link opens a built page and marks the current page",
  { tag: tagsFor(...linked) },
  async ({ page }) => {
    for (const path of linked) {
      await page.goto(path);
      const hrefs = await page
        .locator("nav a, main a")
        .evaluateAll((links) =>
          links.map((link) => (link as HTMLAnchorElement).href),
        );
      expect(hrefs.length, path).toBeGreaterThan(1);
      for (const href of hrefs)
        expect(pages, `${path} ${href}`).toContain(built(href));
    }
    await expect(
      page.locator("nav").getByRole("link", { name: "Badge", exact: true }),
    ).toHaveAttribute("aria-current", "page");
  },
);

test(
  "R-S6 a fixture page shows the fixture alone",
  {
    tag: tagsFor(
      "design/components/badge/default/",
      "design/layouts/frame/default/",
    ),
  },
  async ({ page, request }) => {
    await page.goto("design/components/badge/default/");
    await expect(page.locator("nav")).toHaveCount(0);
    await expect(page.locator("main")).toHaveCount(1);
    await expect(page.locator("main .badge")).toHaveCount(1);
    await page.goto("design/layouts/frame/default/");
    await expect(page.locator("main")).toHaveCount(1);
    const missing = await request.get("design/components/badge/nope/");
    expect(missing.status()).toBe(404);
  },
);

test(
  "R-S6 the site page links each page of the site",
  {
    tag: tagsFor(
      "design/site/",
      ...pages.filter((path) => !path.startsWith("design/")),
    ),
  },
  async ({ page }) => {
    await page.goto("design/site/");
    const hrefs = await page
      .locator("main a")
      .evaluateAll((links) =>
        links.map((link) => (link as HTMLAnchorElement).href),
      );
    expect(hrefs.map(built).sort()).toEqual(
      pages.filter((path) => !path.startsWith("design/")),
    );
  },
);
