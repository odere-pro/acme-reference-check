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
  long: {
    title: "Many rows with long labels against their targets",
    rows: Array.from({ length: 8 }, (_, i) => ({
      label: `Signal ${i + 1} with a long label that must wrap`,
      value: 40 * (i + 1),
      target: 200,
      unit: "lines",
    })),
    texts,
  },
};
