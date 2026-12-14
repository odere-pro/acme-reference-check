import type { Props } from "./ProgressBar.types.ts";

export const fixtures: Record<string, Props> = {
  default: {
    value: 40,
    label: "Read so far",
    text: "40%",
    template: "{percent}%",
  },
  full: { value: 100, label: "Read so far", text: "100%" },
  long: {
    value: 7,
    max: 9,
    label: "Parts of the long document that you read so far",
    text: "78% of the long document",
    template: "{percent}% of the long document",
  },
};
