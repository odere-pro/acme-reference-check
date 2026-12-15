import { describe, expect, it } from "vitest";
import { propRows, shown } from "./props.ts";

describe("workbench props table", () => {
  it("R-S6 gives one table row for each prop, with the value of the default fixture", () => {
    expect(
      propRows({
        types: "export type Props = { label: string; tone?: Tone };",
        fixtures: { default: { label: "PASS" } },
      }),
    ).toEqual([
      ["label", "string", "no", '"PASS"'],
      ["tone", "Tone", "yes", ""],
    ]);
  });

  it("R-S6 finds the value of the default fixture for a quoted prop name", () => {
    expect(
      propRows({
        types: 'export type Props = { "aria-label": string };',
        fixtures: { default: { "aria-label": "x" } },
      }),
    ).toEqual([["aria-label", "string", "no", '"x"']]);
  });

  it("R-S6 gives no row when the folder has no types file", () => {
    expect(propRows({ fixtures: {} })).toEqual([]);
  });

  it("R-S6 shows a value of the default fixture as short JSON", () => {
    expect(shown(undefined)).toBe("");
    expect(shown(3)).toBe("3");
    expect(shown(false)).toBe("false");
    expect(shown(["a", "b"])).toBe('["a","b"]');
    expect(shown(() => 1)).toBe("");
    expect(shown("x".repeat(38))).toBe(`"${"x".repeat(38)}"`);
    expect(shown("x".repeat(39))).toBe(`"${"x".repeat(37)}…`);
    expect(shown("x".repeat(60))).toBe(`"${"x".repeat(37)}…`);
  });
});
