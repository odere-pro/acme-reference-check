import { describe, expect, it } from "vitest";
import { csvOf } from "./csv";

describe("site data files", () => {
  it("R-S4 stops the build when a CSV file of the site data is missing", () => {
    expect(() => csvOf("nope")).toThrow(
      "site data nope.csv is missing: run uv run python scripts/site_export.py",
    );
  });

  it("R-S4 publishes no CSV file", () => {
    expect(Object.keys(import.meta.glob("../pages/**/*.csv.ts"))).toEqual([]);
  });
});
