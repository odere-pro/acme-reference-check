import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { expect, test } from "@playwright/test";
import { check } from "../packages/ui/cli/check.ts";
import { diff } from "../packages/ui/cli/diff.ts";
import { chromium } from "../packages/ui/cli/probe.ts";
import { shot } from "../packages/ui/cli/shot.ts";
import { tagsFor } from "./tags";

test(
  "R-S6 ds shot, ds diff and ds check work with a real browser on the built site",
  { tag: tagsFor("design/components/badge/", "") },
  async ({ baseURL }) => {
    const cwd = mkdtempSync(join(tmpdir(), "ds-e2e-"));
    const browse = { url: baseURL ?? "", cwd, driver: chromium };
    try {
      const one = await shot(
        ["components/badge/", "--width", "375", "--out", "a.png"],
        browse,
      );
      expect(one.err).toBe("");
      expect(one.out).toMatch(/a\.png 375x\d+\n$/);
      const two = await shot(
        ["components/badge/", "--width", "375", "--out", "b.png"],
        browse,
      );
      expect(two.code).toBe(0);
      const same = diff([join(cwd, "a.png"), join(cwd, "b.png")]);
      expect(same.out).toMatch(/^changed \d+ of \d+ pixels/);
      expect(same.code).toBe(0);
      const dark = await shot(
        [
          "components/badge/",
          "--width",
          "375",
          "--mode",
          "dark",
          "--out",
          "c.png",
        ],
        browse,
      );
      expect(dark.code).toBe(0);
      const changed = diff([join(cwd, "a.png"), join(cwd, "c.png")]);
      expect(changed.code).toBe(1);
      const found = await check(["components/badge/", "/"], browse);
      expect(found.out).toBe("ds check: 2 pages, 0 findings\n");
      expect(found.code).toBe(0);
      const missing = await check(["--json", "/missing/"], browse);
      expect(missing.code).toBe(1);
      expect(JSON.parse(missing.out).findings).toEqual(
        ["dark", "light"].map((mode) => ({
          page: "/missing/",
          mode,
          code: "status-404",
          count: 1,
        })),
      );
    } finally {
      rmSync(cwd, { recursive: true, force: true });
    }
  },
);
