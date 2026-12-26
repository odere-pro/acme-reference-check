import { expect, test } from "@playwright/test";
import { tagsFor } from "./tags";
import { watch } from "./watch";

test(
  "R-S5 the watch reports a missing file, a CSP violation, a Trusted Types violation and another host",
  { tag: tagsFor("") },
  async ({ page }) => {
    const found = await watch(page);
    await page.goto("");
    expect(found.problems).toEqual([]);
    const codes = () => found.problems.map((problem) => problem.code);
    await page.evaluate(() => fetch("missing.json").then(() => null));
    await expect.poll(codes).toContain("http-404");
    await page.evaluate(() =>
      fetch("http://localhost/").then(
        () => null,
        () => null,
      ),
    );
    await expect.poll(codes).toContain("csp");
    await page.evaluate(() => {
      try {
        document.createElement("button").setAttribute("onclick", "void 0");
      } catch {
        return;
      }
    });
    await expect.poll(codes).toContain("trusted-types");
    await page.goto("http://localhost/").catch(() => null);
    expect(codes()).toContain("outside-host");
  },
);
