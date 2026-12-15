import { describe, expect, it } from "vitest";
import { SIGNAL_LEGEND, signals } from "./signals";

describe("practices signals", () => {
  it("R-S4 maps each signal row to numbers for the bullet chart", () => {
    expect(
      signals([
        {
          signal: "Developer: PR size",
          value: "182.5",
          target: "300",
          unit: "lines",
        },
      ]),
    ).toEqual([
      { label: "Developer: PR size", value: 182.5, target: 300, unit: "lines" },
    ]);
    expect(SIGNAL_LEGEND).toEqual({ value: "Baseline here", target: "Target" });
  });
});
