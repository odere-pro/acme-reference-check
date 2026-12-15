import type { Props } from "./Legend.types.ts";

export const fixtures: Record<string, Props> = {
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
};
