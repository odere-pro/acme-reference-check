import { readdirSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { registry } from "./registry-files.ts";
import { collect, gaps, workbench } from "./registry.ts";

const folders = (dir: string) =>
  readdirSync(join(import.meta.dirname, "..", dir), { withFileTypes: true })
    .filter((entry) => entry.isDirectory())
    .map((entry) => entry.name);

const sources = {
  components: {
    "../components/Chip/Chip.astro": () => null,
    "../components/Chip/ChipPart.astro": "helper",
    "../layouts/Shell/Shell.astro": () => null,
    "../theme/Base/Base.astro": () => null,
  },
  fixtures: {
    "../components/Chip/Chip.fixtures.ts": {
      fixtures: { default: { label: "A" }, long: { label: "B" } },
    },
  },
  types: {
    "../components/Chip/Chip.types.ts":
      "export type Props = { label: string };",
  },
  docs: {
    "../components/Chip/AGENTS.md": "# Chip",
    "../behaviours/Spy/AGENTS.md": "# Spy",
  },
};

describe("registry", () => {
  it("R-S6 finds each folder of the components and the layouts once, in name order", () => {
    expect(registry.map((entry) => entry.name)).toEqual(
      [...folders("components"), ...folders("layouts")].sort(),
    );
  });

  it("R-S6 reads the component, the fixtures, the types and the AGENTS.md of each folder from the package files", () => {
    const badge = registry.find((entry) => entry.name === "Badge");
    expect(badge?.kind).toBe("component");
    expect(typeof badge?.component).toBe("function");
    expect(Object.keys(badge?.fixtures ?? {})).toContain("pass");
    expect(badge?.types).toContain("export type Props");
    expect(badge?.agents).toContain("Bottom line");
    expect(registry.find((entry) => entry.name === "Frame")?.kind).toBe(
      "layout",
    );
  });

  it("R-S6 gives each folder a component, an AGENTS.md, fixtures and a Props type", () => {
    for (const entry of registry) {
      expect(typeof entry.component, entry.name).toBe("function");
      expect(entry.agents, entry.name).toBeTruthy();
      expect(Object.keys(entry.fixtures).length, entry.name).toBeGreaterThan(0);
      expect(entry.types, entry.name).toMatch(
        /export\s+(type|interface)\s+Props\b/,
      );
    }
  });

  it("R-S6 keeps a folder that has only some of its files and skips each folder outside the components and the layouts", () => {
    const entries = collect(sources);
    expect(entries.map((entry) => [entry.name, entry.kind])).toEqual([
      ["Chip", "component"],
      ["Shell", "layout"],
    ]);
    expect(entries[1]?.fixtures).toEqual({});
    expect(entries[1]?.agents).toBeUndefined();
    expect(typeof entries[0]?.component).toBe("function");
  });

  it("R-S6 lists the folders that miss Props, a default fixture or a long fixture", () => {
    expect(gaps(collect(sources))).toEqual([
      { name: "Shell", missing: ["Props", "default", "long"] },
    ]);
  });

  it("R-S6 needs an exported Props type, not only a types file", () => {
    const entry = {
      name: "Tag",
      kind: "component" as const,
      fixtures: { default: {}, long: {} },
    };
    for (const types of [
      "export type Tone = string;",
      "type Props = {};",
      "export type PropsLike = {};",
      "export type Tone = Props;",
    ]) {
      expect(gaps([{ ...entry, types }]), types).toEqual([
        { name: "Tag", missing: ["Props"] },
      ]);
    }
    expect(gaps([{ ...entry, types: "export interface Props {}" }])).toEqual(
      [],
    );
  });

  it("R-S6 gives each folder of the package a Props type, a default fixture and a long fixture", () => {
    expect(gaps(registry)).toEqual([]);
  });

  it("R-S6 writes the workbench data: each component, each fixture and each page", () => {
    expect(
      workbench(collect(sources), ["CodeCopy"], ["guidelines/motion/"]),
    ).toEqual({
      components: [
        {
          name: "Chip",
          kind: "component",
          page: "components/chip/",
          fixtures: [
            { name: "default", page: "components/chip/default/" },
            { name: "long", page: "components/chip/long/" },
          ],
        },
        { name: "Shell", kind: "layout", page: "layouts/shell/", fixtures: [] },
      ],
      patterns: [{ name: "CodeCopy", page: "patterns/code-copy/" }],
      pages: [
        "",
        "components/chip/",
        "components/chip/default/",
        "components/chip/long/",
        "layouts/shell/",
        "patterns/code-copy/",
        "foundations/colour/",
        "foundations/type/",
        "foundations/space/",
        "foundations/radius/",
        "foundations/screens/",
        "foundations/modes/",
        "foundations/print/",
        "guidelines/motion/",
      ],
    });
  });

  it("R-S6 gives each page of the package data once", () => {
    const { pages } = workbench(registry);
    expect(new Set(pages).size).toBe(pages.length);
    expect(pages).toContain("components/badge/pass/");
    expect(pages).toContain("components/data-table/");
    expect(pages).toContain("layouts/doc-layout/");
    expect(pages).toContain("foundations/colour/");
    expect(pages).toContain("foundations/print/");
  });
});
