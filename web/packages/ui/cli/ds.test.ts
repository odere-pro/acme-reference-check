import { spawnSync } from "node:child_process";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { afterEach, beforeEach, describe, expect, it } from "vitest";
import { registry } from "../workbench/registry-files.ts";
import { data as endpoint } from "../workbench/endpoint.ts";
import { patterns } from "../workbench/patterns.ts";
import { collect } from "../workbench/registry.ts";
import { patternNames, run, sources } from "./ds.ts";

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
    `---\ndescription: "x"\n---\n\n# ${name}\n\n**Bottom line:** A short label of ${name}.  \n\n## Why\n`,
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
  put(join(pkg, "workbench", "patterns", "CodeCopy.astro"), "<div />");
  put(
    join(site, "pages", "index.astro"),
    '---\nimport { Badge, DataTable } from "odere_ds";\n---\n<Badge label="a" />\n<p>Badge</p>\n<DataTable rows={[]} /><Badge\n  label="b"\n/>\n',
  );
  put(
    join(site, "lib", "tone.ts"),
    'import type { BadgeTone } from "odere_ds";\n',
  );
  put(join(site, "pages", "notes.md"), "<Badge />\n");
  put(
    join(site, "pages", "home.astro"),
    '---\nimport {\n  Badge,\n  Frame as UiFrame,\n} from "odere_ds";\nimport Frame from "../layouts/Frame.astro";\nconst note = "Frame from odere_ds";\n---\n<Frame>\n<UiFrame title="x"><Badge/></UiFrame>\n</Frame>\n',
  );
  put(
    join(site, "lib", "chip.tsx"),
    'import { DataTable as Grid } from "odere_ds";\nexport const chip = <Grid rows={[]} />;\n',
  );
});

afterEach(() => {
  rmSync(top, { recursive: true, force: true });
});

describe("ds command", () => {
  it("R-S6 lists each component, layout, pattern and page as text or JSON", async () => {
    const text = await ds("list");
    expect(text.code).toBe(0);
    expect(text.out.split("\n")).toEqual([
      "component Badge components/badge/",
      "component DataTable components/data-table/",
      "layout Frame layouts/frame/",
      "pattern CodeCopy patterns/code-copy/",
      "pattern FilteredTable patterns/filtered-table/",
      "",
    ]);
    const json = await ds("list", "--json");
    expect(json.code).toBe(0);
    const data = JSON.parse(json.out);
    expect(data.components).toEqual([
      { name: "Badge", kind: "component", page: "components/badge/" },
      { name: "DataTable", kind: "component", page: "components/data-table/" },
      { name: "Frame", kind: "layout", page: "layouts/frame/" },
    ]);
    expect(data.patterns).toEqual([
      { name: "CodeCopy", page: "patterns/code-copy/" },
      { name: "FilteredTable", page: "patterns/filtered-table/" },
    ]);
    expect(data.pages).toContain("components/badge/pass/");
    expect(data.pages).toContain("patterns/filtered-table/");
    expect(data.pages[0]).toBe("");
    expect(data.pages.slice(-2)).toEqual(["site/", "changes/"]);
  });

  it("R-S6 shows the props, the fixtures, the page and the summary of a component", async () => {
    const json = await ds("show", "Badge", "--json");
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
    const text = await ds("show", "Frame");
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

  it("R-S6 finds each use of a component in the site, with the file and the line", async () => {
    put(
      join(site, "lib", "types.ts"),
      'import type { Badge } from "odere_ds";\nimport { type Badge as B } from "odere_ds";\n',
    );
    const json = await ds("--json", "usage", "Badge");
    expect(json.code).toBe(0);
    expect(JSON.parse(json.out)).toEqual({
      name: "Badge",
      uses: [
        { file: "pages/home.astro", line: 3 },
        { file: "pages/home.astro", line: 10 },
        { file: "pages/index.astro", line: 2 },
        { file: "pages/index.astro", line: 4 },
        { file: "pages/index.astro", line: 6 },
      ],
    });
    expect(json.out).not.toContain("label");
    expect((await ds("usage", "DataTable")).out).toBe(
      "lib/chip.tsx:1\nlib/chip.tsx:2\npages/index.astro:2\npages/index.astro:6\n",
    );
    expect((await ds("usage", "Frame")).out).toBe(
      "pages/home.astro:4\npages/home.astro:10\n",
    );
    rmSync(join(site, "pages", "home.astro"));
    expect((await ds("usage", "Frame", "--json")).out).toBe(
      '{"name":"Frame","uses":[]}\n',
    );
  });

  it("R-S6 gives the code 2 and a usage line for bad use", async () => {
    for (const args of [
      [],
      ["paint"],
      ["show"],
      ["show", "Nothing"],
      ["usage"],
      ["usage", "Nothing", "--json"],
      ["list", "extra"],
      ["show", "Badge", "extra"],
    ]) {
      const result = await ds(...args);
      expect(result.code, args.join(" ")).toBe(2);
      expect(result.out).toBe("");
      expect(result.err).toMatch(/^ds: /);
    }
  });

  it("R-S6 gives the code 2 when the site folder is missing", async () => {
    rmSync(site, { recursive: true });
    const result = await ds("usage", "Badge");
    expect(result.code).toBe(2);
    expect(result.err).toBe(`ds: no site folder ${site}\n`);
  });

  it("R-S6 reads the same components, fixtures and patterns as the workbench", async () => {
    const real = join(import.meta.dirname, "..");
    const shape = (entries: typeof registry) =>
      entries.map((entry) => [
        entry.name,
        entry.kind,
        Object.keys(entry.fixtures),
      ]);
    expect(shape(collect(sources(real)))).toEqual(shape(registry));
    expect(patternNames(real)).toEqual(patterns.map((item) => item.name));
    const listed = await run(["list", "--json"], { pkg: real, site });
    expect(JSON.parse(listed.out).pages).toEqual(endpoint.pages);
  });

  it("R-S6 runs under plain Node, with no Vite and no import.meta.glob", async () => {
    const real = join(import.meta.dirname, "..");
    const result = spawnSync(
      process.execPath,
      [join(import.meta.dirname, "cli-ds.ts"), "list", "--json"],
      { cwd: join(real, "..", ".."), encoding: "utf8" },
    );
    expect(result.stderr).toBe("");
    expect(result.status).toBe(0);
    expect(JSON.parse(result.stdout).pages).toEqual(endpoint.pages);
    const token = spawnSync(
      process.execPath,
      [join(import.meta.dirname, "cli-ds.ts"), "token", "get", "core.space.1"],
      { encoding: "utf8" },
    );
    expect(token.stderr).toBe("");
    expect(token.stdout).toMatch(/^core\.space\.1 dimension /);
    const bad = spawnSync(
      process.execPath,
      [join(import.meta.dirname, "cli-ds.ts"), "paint"],
      { encoding: "utf8" },
    );
    expect(bad.status).toBe(2);
  });
});
