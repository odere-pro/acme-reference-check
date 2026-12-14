import { describe, expect, it } from "vitest";
import { registry } from "../registry-files.ts";
import { stateGroups } from "./states.ts";

describe("workbench state groups", () => {
  it("R-S6 puts the default fixture first, then the variants, then the long fixture", () => {
    expect(stateGroups({ long: {}, pass: {}, default: {}, fail: {} })).toEqual([
      { id: "default", title: "Default", fixtures: ["default"] },
      { id: "variants", title: "Variants", fixtures: ["pass", "fail"] },
      { id: "long", title: "Long content", fixtures: ["long"] },
    ]);
  });

  it("R-S6 gives no group that has no fixture", () => {
    expect(stateGroups({ default: {}, long: {} })).toEqual([
      { id: "default", title: "Default", fixtures: ["default"] },
      { id: "long", title: "Long content", fixtures: ["long"] },
    ]);
  });

  it("R-S6 gives no group for no fixture and one group for variants only", () => {
    expect(stateGroups({})).toEqual([]);
    expect(stateGroups({ pass: {} })).toEqual([
      { id: "variants", title: "Variants", fixtures: ["pass"] },
    ]);
  });

  it("R-S6 puts each fixture of the package in one group only", () => {
    expect(registry.length).toBeGreaterThan(0);
    for (const entry of registry) {
      const grouped = stateGroups(entry.fixtures).flatMap(
        (group) => group.fixtures,
      );
      expect(grouped.sort(), entry.name).toEqual(
        Object.keys(entry.fixtures).sort(),
      );
    }
  });
});
