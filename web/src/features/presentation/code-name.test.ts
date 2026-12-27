import { describe, expect, it } from "vitest";
import { codeName } from "./code-name";

describe("codeName", () => {
  it("R-S4 names a block by its commands, with no comment line", () => {
    expect(codeName("# Start it\n\nmake api\n  make check\n")).toBe(
      "make api make check",
    );
  });

  it("R-S4 keeps the text of a block that has only comments", () => {
    expect(codeName("# Start it\n")).toBe("# Start it");
    expect(codeName("")).toBe("");
  });

  it("R-S4 cuts a long name", () => {
    expect(codeName("a".repeat(80))).toBe("a".repeat(80));
    expect(codeName("a".repeat(81))).toBe(`${"a".repeat(79)}…`);
  });
});
