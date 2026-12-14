import type { Props } from "./Legend.types.ts";

export const fixtures: Record<string, Props> = {
  default: {
    items: [
      { key: "s1", label: "First step" },
      { key: "done", label: "Measured" },
    ],
  },
  series: {
    items: [
      { key: "s1", label: "First step" },
      { key: "s2", label: "Second step" },
      { key: "done", label: "Measured" },
    ],
  },
  target: {
    items: [
      { key: "done", label: "Value now" },
      { key: "target", label: "Target" },
    ],
  },
  long: {
    items: (
      ["s1", "s2", "s3", "s4", "s5", "s6", "done", "target"] as const
    ).map((key, i) => ({
      key,
      label: `Key ${i + 1} with a long label that wraps`,
    })),
  },
};
