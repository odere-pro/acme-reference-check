import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { afterEach, beforeEach, describe, expect, it } from "vitest";
import { run } from "./ds.ts";

let top: string;
let pkg: string;
let site: string;

function put(path: string, text: string): void {
  mkdirSync(join(path, ".."), { recursive: true });
  writeFileSync(path, text);
}

function part(group: string, name: string, fixtures: string[]): void {
  const dir = join(pkg, group, name);
  put(join(dir, `${name}.astro`), "<span />");
  put(
    join(dir, `${name}.types.ts`),
    "export type Props = {\n  label: string;\n  tone?: 'pass' | 'fail';\n};\n",
  );
  put(
    join(dir, `${name}.fixtures.ts`),
    `import type { Props } from "./${name}.types.ts";\n\nexport const fixtures: Record<string, Props> = {\n${fixtures
      .map((fixture) => `  "${fixture}": { label: "SECRET-TEXT" },`)
      .join("\n")}\n};\n`,
  );
  put(
    join(dir, "AGENTS.md"),
    `---\ndescription: "x"\n---\n\n# ${name}\n\n**Bottom line:** A short label of ${name}.\n\n## Why\n`,
  );
}

function ds(...args: string[]) {
  return run(args, { pkg, site });
}

beforeEach(() => {
  top = mkdtempSync(join(tmpdir(), "ds-"));
  pkg = join(top, "ui");
  site = join(top, "src");
  part("components", "Badge", ["default", "long", "pass"]);
  part("components", "DataTable", ["default", "long"]);
  part("layouts", "Frame", ["default", "long"]);
  put(join(pkg, "components", "Badge", "Dot.astro"), "<i />");
  put(join(pkg, "workbench", "patterns", "FilteredTable.astro"), "<div />");
  put(
    join(site, "pages", "index.astro"),
    '---\nimport { Badge, DataTable } from "odere_ds";\n---\n<Badge label="a" />\n<p>Badge</p>\n<DataTable rows={[]} /><Badge\n  label="b"\n/>\n',
  );
  put(
    join(site, "lib", "tone.ts"),
    'import type { BadgeTone } from "odere_ds";\n',
  );
  put(join(site, "pages", "notes.md"), "<Badge />\n");
});

afterEach(() => {
  rmSync(top, { recursive: true, force: true });
});

describe("ds command", () => {
  it("R-S6 lists each component, layout, pattern and page as text or JSON", () => {
    const text = ds("list");
    expect(text.code).toBe(0);
    expect(text.out.split("\n")).toEqual([
      "component Badge components/badge/",
      "component DataTable components/data-table/",
      "layout Frame layouts/frame/",
      "pattern FilteredTable patterns/filtered-table/",
      "",
    ]);
    const json = ds("list", "--json");
    expect(json.code).toBe(0);
    const data = JSON.parse(json.out);
    expect(data.components).toEqual([
      { name: "Badge", kind: "component", page: "components/badge/" },
      { name: "DataTable", kind: "component", page: "components/data-table/" },
      { name: "Frame", kind: "layout", page: "layouts/frame/" },
    ]);
    expect(data.patterns).toEqual([
      { name: "FilteredTable", page: "patterns/filtered-table/" },
    ]);
    expect(data.pages).toContain("components/badge/pass/");
    expect(data.pages).toContain("patterns/filtered-table/");
    expect(data.pages[0]).toBe("");
  });

  it("R-S6 shows the props, the fixtures, the page and the summary of a component", () => {
    const json = ds("show", "Badge", "--json");
    expect(json.code).toBe(0);
    expect(JSON.parse(json.out)).toEqual({
      name: "Badge",
      kind: "component",
      page: "components/badge/",
      folder: "components/Badge",
      fixtures: ["default", "long", "pass"],
      props: [
        { name: "label", type: "string", optional: false },
        { name: "tone", type: "'pass' | 'fail'", optional: true },
      ],
      summary: "A short label of Badge.",
    });
    expect(json.out).not.toContain("SECRET-TEXT");
    const text = ds("show", "Frame");
    expect(text.code).toBe(0);
    expect(text.out).toBe(
      [
        "layout Frame layouts/frame/",
        "folder: layouts/Frame",
        "summary: A short label of Frame.",
        "fixtures: default, long",
        "props: label: string; tone?: 'pass' | 'fail'",
        "",
      ].join("\n"),
    );
  });

  it("R-S6 finds each use of a component in the site, with the file and the line", () => {
    const json = ds("usage", "Badge", "--json");
    expect(json.code).toBe(0);
    expect(JSON.parse(json.out)).toEqual({
      name: "Badge",
      uses: [
        { file: "pages/index.astro", line: 2 },
        { file: "pages/index.astro", line: 4 },
        { file: "pages/index.astro", line: 6 },
      ],
    });
    expect(json.out).not.toContain("label");
    expect(ds("usage", "DataTable").out).toBe(
      "pages/index.astro:2\npages/index.astro:6\n",
    );
    expect(ds("usage", "Frame", "--json").out).toBe(
      '{"name":"Frame","uses":[]}\n',
    );
  });

  it("R-S6 gives the code 2 and a usage line for bad use", () => {
    for (const args of [
      [],
      ["paint"],
      ["show"],
      ["show", "Nothing"],
      ["usage"],
      ["usage", "Nothing", "--json"],
      ["list", "extra"],
    ]) {
      const result = ds(...args);
      expect(result.code, args.join(" ")).toBe(2);
      expect(result.out).toBe("");
      expect(result.err).toMatch(/^ds: /);
    }
  });
});
