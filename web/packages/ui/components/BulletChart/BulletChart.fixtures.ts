import type { Props } from "./BulletChart.types.ts";

const texts = {
  scale: "Scale 0 to",
  value: "Value now",
  valueKey: "Value now",
  targetKey: "Target",
};

export const fixtures: Record<string, Props> = {
  default: {
    title: "Rows against their targets",
    rows: [{ label: "Change size", value: 182.5, target: 300, unit: "lines" }],
    texts,
  },
  two: {
    title: "Rows against their targets",
    rows: [
      { label: "Change size", value: 182.5, target: 300, unit: "lines" },
      { label: "Review time", value: 3, target: 2, unit: "h" },
    ],
    texts,
  },
};
