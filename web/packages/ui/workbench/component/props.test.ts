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

  it("R-S6 gives no row when the folder has no types file", () => {
    expect(propRows({ fixtures: {} })).toEqual([]);
  });

  it("R-S6 shows a value of the default fixture as short JSON", () => {
    expect(shown(undefined)).toBe("");
    expect(shown(3)).toBe("3");
    expect(shown(false)).toBe("false");
    expect(shown(["a", "b"])).toBe('["a","b"]');
    expect(shown("x".repeat(60))).toBe(`"${"x".repeat(37)}…`);
  });
});
