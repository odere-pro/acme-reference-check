import type { Props } from "./StatTiles.types.ts";

export const fixtures: Record<string, Props> = {
  default: {
    tiles: [
      {
        name: "First measure",
        value: "95%",
        detail: "The share of items that pass",
        base: "Before: 0% · Goal: 95% or more",
      },
      {
        name: "Second measure",
        value: "4%",
        detail: "1 of 25 items failed",
        base: "Before: 0% · Goal: 10% or less",
      },
    ],
  },
  long: {
    tiles: Array.from({ length: 6 }, (_, i) => ({
      name: `Measure ${i + 1} with a long name that wraps`,
      value: `${90 + i}.95%`,
      detail: "The share of the items that pass each check of the full batch",
      base: "Before: 0% · Goal: 95% or more · Last run: 90%",
    })),
  },
};
