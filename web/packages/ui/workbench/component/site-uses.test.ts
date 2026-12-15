import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { importsOf, readSite, siteUses } from "./site-uses.ts";

const files = {
  "src/pages/index.astro": `---
import {
  Badge,
  Frame as UiFrame,
  type BadgeTone,
} from "odere_ds";
---
<Badge label="A" />`,
  "src/features/a.astro": '---\nimport { Badge } from "odere_ds";\n---\n',
  "src/features/e.astro": '<p>import { Lead } from "odere_ds";</p>',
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

  it("R-S6 finds named value imports only, not a namespace, a re-export or a subpath", () => {
    expect(
      siteUses(
        {
          "src/a.ts": 'import * as ds from "odere_ds";',
          "src/b.ts": 'export { Badge } from "odere_ds";',
          "src/c.ts": 'import { Badge } from "odere_ds/workbench";',
          "src/d.ts": 'import { type Badge } from "odere_ds";',
        },
        ["Badge"],
      ),
    ).toEqual({ Badge: [] });
  });

  it("R-S6 reads a default import before the braces and a comment between the names", () => {
    expect(
      siteUses(
        {
          "src/a.ts": `import {
  Lead, // a note
  // Kicker,
  Badge,
} from "odere_ds";`,
          "src/b.ts": 'import Site, { Table } from "odere_ds";',
        },
        ["Badge", "Lead", "Kicker", "Table"],
      ),
    ).toEqual({
      Badge: ["src/a.ts"],
      Lead: ["src/a.ts"],
      Kicker: [],
      Table: ["src/b.ts"],
    });
  });

  it("R-S6 gives the local name and the line of each import in a page", () => {
    expect(
      importsOf(
        "src/pages/index.astro",
        files["src/pages/index.astro"],
        "Frame",
      ),
    ).toEqual([{ local: "UiFrame", line: 4 }]);
  });

  it("R-S6 finds no use in a type-only import", () => {
    expect(
      importsOf(
        "src/a.ts",
        'import type { Badge } from "odere_ds";\nimport { type Badge as B } from "odere_ds";',
        "Badge",
      ),
    ).toEqual([]);
  });

  it("R-S6 finds no use in an import that a comment holds", () => {
    expect(
      siteUses(
        {
          "src/a.ts": '// import { Badge } from "odere_ds";',
          "src/b.ts": '/* import { Badge } from "odere_ds"; */',
        },
        ["Badge"],
      ),
    ).toEqual({ Badge: [] });
  });

  it("R-S6 reads the code files under the source folder of a site, with no test file", () => {
    const root = mkdtempSync(join(tmpdir(), "ds-site-"));
    const src = join(root, "src");
    mkdirSync(join(src, "pages"), { recursive: true });
    mkdirSync(join(src, "a.test.d"), { recursive: true });
    writeFileSync(join(src, "a.test.d", "kept.ts"), "D");
    writeFileSync(join(src, "pages", "index.astro"), "A");
    writeFileSync(join(src, "pages", "x.test.ts"), "B");
    writeFileSync(join(src, "pages", "notes.css"), "C");
    writeFileSync(join(src, "pages", "notes.md"), "E");
    expect(readSite(src)).toEqual({
      "src/a.test.d/kept.ts": "D",
      "src/pages/index.astro": "A",
    });
    rmSync(root, { recursive: true, force: true });
  });

  it("R-S6 reads no file when the source folder does not exist", () => {
    expect(readSite(join(tmpdir(), "ds-no-site-folder"))).toEqual({});
  });
});
