import { describe, expect, it } from "vitest";
import { registry } from "../registry-files.ts";
import { readProps } from "./read-props.ts";

const PROPS = /export\s+(type|interface)\s+Props\b/;

const badge = `import type { Tone } from "./Tone.ts";

export type Props = {
  label: string;
  tone?: Tone;
  texts: {
    budget: string;
    measured: string;
  };
};`;

describe("workbench props reader", () => {
  it("R-S6 reads the name, the type on one line and the optional mark of each prop of a plain type literal", () => {
    expect(readProps(badge)).toEqual([
      { name: "label", type: "string", optional: false },
      { name: "tone", type: "Tone", optional: true },
      {
        name: "texts",
        type: "{ budget: string; measured: string; }",
        optional: false,
      },
    ]);
  });

  it("R-S6 reads no prop from an interface, an intersection or a file with no Props", () => {
    expect(readProps("export interface Props { label: string }")).toEqual([]);
    expect(readProps("export type Props = Base & { label: string };")).toEqual(
      [],
    );
    expect(readProps("export type Other = { label: string };")).toEqual([]);
  });

  it("R-S6 skips a method and gives the type unknown to a prop with no type", () => {
    expect(readProps("export type Props = { run(): void; label };")).toEqual([
      { name: "label", type: "unknown", optional: false },
    ]);
  });

  it("R-S6 reads a quoted name without its quotes and a long union on one line", () => {
    expect(
      readProps(`export type Props = {
  "aria-label": string;
  tone:
    | "a"
    | "b";
};`),
    ).toEqual([
      { name: "aria-label", type: "string", optional: false },
      { name: "tone", type: '"a" | "b"', optional: false },
    ]);
  });

  it("R-S6 reads the first Props only and no prop from a type in brackets", () => {
    expect(
      readProps(
        "type Props = { a: string };\nexport type Props = { b: string };",
      ),
    ).toEqual([{ name: "a", type: "string", optional: false }]);
    expect(readProps("export type Props = ({ a: string });")).toEqual([]);
  });

  it("R-S6 finds at least one prop for each component and layout that has Props", () => {
    expect(
      registry.filter((entry) => PROPS.test(entry.types ?? "")).length,
    ).toBeGreaterThan(0);
    for (const entry of registry) {
      if (PROPS.test(entry.types ?? "")) {
        expect(readProps(entry.types ?? "").length, entry.name).toBeGreaterThan(
          0,
        );
      }
    }
  });

  it("R-S6 finds each prop that a fixture gives", () => {
    expect(registry.length).toBeGreaterThan(0);
    for (const entry of registry) {
      const names = readProps(entry.types ?? "").map((prop) => prop.name);
      for (const [fixture, props] of Object.entries(entry.fixtures)) {
        for (const key of Object.keys(props)) {
          expect(names, `${entry.name} ${fixture}`).toContain(key);
        }
      }
    }
  });
});
