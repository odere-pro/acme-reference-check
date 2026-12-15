import { describe, expect, it } from "vitest";
import { named, patterns } from "./patterns.ts";

describe("workbench patterns", () => {
  it("R-S6 names each pattern from its file, in name order", () => {
    const view = () => null;
    expect(
      named({
        "./patterns/Zed.astro": view,
        "./patterns/CodeCopy.astro": view,
      }),
    ).toEqual([
      { name: "CodeCopy", component: view },
      { name: "Zed", component: view },
    ]);
  });

  it("R-S6 finds the patterns of the package", () => {
    expect(patterns.map((pattern) => pattern.name)).toEqual([
      "CodeCopy",
      "FilteredTable",
    ]);
    for (const pattern of patterns)
      expect(typeof pattern.component).toBe("function");
  });
});
