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
};
