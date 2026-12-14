import { gzipSync } from "node:zlib";
import { expect, test } from "@playwright/test";
import { eachPage } from "./pages";
import { tagsFor } from "./tags";

const BUDGET = 30 * 1024;

eachPage((path) => {
  test(
    `R-S6 /${path} loads 30 KB of gzip JavaScript or less`,
    { tag: tagsFor(path) },
    async ({ page }) => {
      const sizes: Promise<number>[] = [];
      page.on("response", (response) => {
        if (response.request().resourceType() === "script")
          sizes.push(response.body().then((body) => gzipSync(body).length));
      });
      await page.goto(path);
      await page.waitForLoadState("networkidle");
      const total = (await Promise.all(sizes)).reduce((a, b) => a + b, 0);
      expect(total).toBeGreaterThan(0);
      expect(total).toBeLessThanOrEqual(BUDGET);
    },
  );
});
