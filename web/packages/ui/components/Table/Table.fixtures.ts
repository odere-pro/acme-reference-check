import type { Props } from "./Table.types.ts";

export const fixtures: Record<string, Props> = {
  default: {
    caption: "Results of each run",
    head: ["Case", "Result", "Time (s)"],
    rows: [
      ["case-01", "PASS", "1.2"],
      ["case-02", "FAIL", "0.9"],
    ],
    numeric: [2],
  },
};
