import type { Props } from "./Toc.types.ts";

export const fixtures: Record<string, Props> = {
  default: {
    part: "1",
    label: "On this part",
    items: [
      { id: "setup", label: "Set up" },
      { id: "run", label: "Run it" },
    ],
  },
  long: {
    part: "1",
    label: "All the sections of this part",
    items: Array.from({ length: 12 }, (_, i) => ({
      id: `long-section-${i + 1}`,
      label: `Section ${i + 1} with a long title that wraps`,
    })),
  },
};
