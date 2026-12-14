import type { Props } from "./BarChart.types.ts";

export const fixtures: Record<string, Props> = {
  default: {
    title: "Time budget against the target",
    steps: [
      { label: "First step", value: 0.5 },
      { label: "Second step", value: 1.5 },
    ],
    target: 2,
    measured: 1.723,
    unit: "s",
    texts: {
      budget: "Budget for each step",
      measured: "Second step, measured",
      target: "Target",
      measuredKey: "Measured",
    },
  },
  long: {
    title: "Time budget of each step of a long run against the target time",
    steps: Array.from({ length: 6 }, (_, i) => ({
      label: `Step ${i + 1} with a long label that wraps`,
      value: 0.25 * (i + 1),
    })),
    target: 6,
    measured: 5.25,
    unit: "s",
    texts: {
      budget: "Budget for each step of the run",
      measured: "Last step, measured over the target",
      target: "Target time for the full run",
      measuredKey: "Measured time",
    },
  },
};
