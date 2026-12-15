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
  long: {
    caption: "Results of each run in a long batch, with long values that wrap",
    head: ["Case", "Result", "Time (s)", "Note"],
    rows: Array.from({ length: 12 }, (_, i) => [
      `case-${String(i + 1).padStart(2, "0")}`,
      i % 4 ? "PASS" : "FAIL",
      (0.5 + i / 10).toFixed(1),
      `A long note for case ${i + 1} that must wrap in a narrow column`,
    ]),
    numeric: [2],
  },
};
