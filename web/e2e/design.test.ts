import { expect, test } from "@playwright/test";
import { CSP } from "../src/lib/csp";
import { pages } from "./pages";

const design = pages.filter((path) => path.startsWith("design/"));

const built = (url: string) =>
  new URL(url).pathname.replace(/^\/acme-reference-check\//, "");

test("R-S6 each design page has the CSP meta of the site", async ({ page }) => {
  expect(design.length).toBeGreaterThan(1);
  for (const path of design) {
    await page.goto(path);
    await expect(
      page.locator('head meta[http-equiv="Content-Security-Policy"]'),
      path,
    ).toHaveAttribute("content", CSP);
  }
});

test("R-S6 the site serves design/workbench.json", async ({ request }) => {
  const response = await request.get("design/workbench.json");
  expect(response.status()).toBe(200);
  const data = (await response.json()) as { pages: string[] };
  expect(data.pages).toEqual(
    expect.arrayContaining(["", "patterns/filtered-table/"]),
  );
});

test("R-S6 each design link opens a built page and marks the current page", async ({
  page,
}) => {
  for (const path of ["design/", "design/components/badge/"]) {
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
});
