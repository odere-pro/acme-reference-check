import type { Props } from "./VisuallyHidden.types.ts";

export const fixtures: Record<string, Props> = {
  default: { text: "Opens in a new tab" },
  long: {
    text: "Opens in a new tab. The new tab shows the full text of the document.",
  },
};
