import type { Props } from "./ProgressBar.types.ts";

export const fixtures: Record<string, Props> = {
  default: {
    value: 40,
    label: "Read so far",
    text: "40%",
    template: "{percent}%",
  },
  full: { value: 100, label: "Read so far", text: "100%" },
};
