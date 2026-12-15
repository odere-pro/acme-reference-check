import { describe, expect, it } from "vitest";
import { registry } from "../registry-files.ts";
import { aboutOf, behaviours, behavioursOf, usesOf } from "./behaviours.ts";

const agents = `| File | What it does |
|---|---|
| \`copy.ts\` | Copies the text of a code block |
| \`mode.ts\` | Switches the mode and stores it under \`theme\` |
`;

describe("workbench behaviours", () => {
  it("R-S6 finds each behaviour that a component source imports, once and in name order", () => {
    expect(
      behavioursOf(`import { bindCopy } from "../../behaviours/copy.ts";
import { a } from "../../behaviours/charts.ts";
import { b } from "../../behaviours/copy.ts";`),
    ).toEqual(["charts", "copy"]);
    expect(behavioursOf("<p>No script</p>")).toEqual([]);
    expect(
      behavioursOf(`// see behaviours/mode.ts
import { c } from "../../behaviours/copy";`),
    ).toEqual([]);
  });

  it("R-S6 reads what each behaviour does from the table of behaviours/AGENTS.md", () => {
    expect(aboutOf(agents)).toEqual({
      copy: "Copies the text of a code block",
      mode: "Switches the mode and stores it under theme",
    });
  });

  it("R-S6 reads the second cell of a row with extra spaces or a third column", () => {
    expect(aboutOf("|  `a.ts`  |  x  |\n| `b.ts` | y | z |")).toEqual({
      a: "x",
      b: "y",
    });
  });

  it("R-S6 joins the text and the keys of each behaviour of a source", () => {
    expect(
      usesOf('import "../../behaviours/mode.ts";', aboutOf(agents), {
        mode: [{ key: "T", does: "Switches the mode" }],
      }),
    ).toEqual([
      {
        name: "mode",
        does: "Switches the mode and stores it under theme",
        keys: [{ key: "T", does: "Switches the mode" }],
      },
    ]);
    expect(usesOf('import "../../behaviours/x.ts";', {}, {})).toEqual([
      { name: "x", does: "", keys: [] },
    ]);
  });

  it("R-S6 gives each behaviour that a folder of the package uses a text in behaviours/AGENTS.md", () => {
    const used = registry.flatMap((entry) => behaviours(entry.name));
    expect(used.length).toBeGreaterThan(0);
    for (const use of used) expect(use.does, use.name).not.toBe("");
  });

  it("R-S6 shows the behaviour and the keys of the package components", () => {
    expect(behaviours("CopyButton").map((use) => use.name)).toEqual(["copy"]);
    expect(behaviours("Badge")).toEqual([]);
    for (const name of ["CopyButton", "FilterBar"]) {
      expect(
        behaviours(name).flatMap((use) => use.keys.map((k) => k.key)),
        name,
      ).toContain("Enter, Space");
    }
    expect(
      behaviours("ModeSwitch").flatMap((use) => use.keys.map((k) => k.key)),
    ).toContain("T");
  });
});
