import type { Props } from "./PartNav.types.ts";

export const fixtures: Record<string, Props> = {
  default: {
    label: "Parts",
    counter: "Part {part} of {total}",
    parts: [
      { id: "overview", number: "1", label: "1 Overview · 3 min" },
      { id: "try", number: "2", label: "2 Try it · 5 min" },
    ],
  },
  long: {
    label: "All the parts",
    counter: "Part {part} of {total}",
    parts: Array.from({ length: 12 }, (_, i) => ({
      id: `long-part-${i + 1}`,
      number: `${i + 21}`,
      label: `${i + 21} A part with a long title · ${i + 2} min`,
    })),
  },
};
