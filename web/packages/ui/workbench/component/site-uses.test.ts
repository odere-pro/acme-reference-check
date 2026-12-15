import { mkdirSync, mkdtempSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { readSite, siteUses } from "./site-uses.ts";

const files = {
  "src/pages/index.astro": `import {
  Badge,
  Frame as UiFrame,
  type BadgeTone,
} from "odere_ds";`,
  "src/features/a.astro": 'import { Badge } from "odere_ds";',
  "src/features/b.ts": 'import type { Table } from "odere_ds";',
  "src/features/c.ts": 'import { Lead } from "other";',
};

describe("workbench use on the site", () => {
  it("R-S6 lists the files that import each component from odere_ds, in path order", () => {
    expect(siteUses(files, ["Badge", "Frame", "Table", "Lead"])).toEqual({
      Badge: ["src/features/a.astro", "src/pages/index.astro"],
      Frame: ["src/pages/index.astro"],
      Table: [],
      Lead: [],
    });
  });

  it("R-S6 reads the code files under the source folder of a site, with no test file", () => {
    const root = mkdtempSync(join(tmpdir(), "ds-site-"));
    const src = join(root, "src");
    mkdirSync(join(src, "pages"), { recursive: true });
    writeFileSync(join(src, "pages", "index.astro"), "A");
    writeFileSync(join(src, "pages", "x.test.ts"), "B");
    writeFileSync(join(src, "pages", "notes.css"), "C");
    expect(readSite(src)).toEqual({ "src/pages/index.astro": "A" });
  });

  it("R-S6 reads no file when the source folder does not exist", () => {
    expect(readSite(join(tmpdir(), "ds-no-site-folder"))).toEqual({});
  });
});
