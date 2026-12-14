import type { Props } from "./Part.types.ts";

export const fixtures: Record<string, Props> = {
  default: {
    id: "overview",
    number: "1",
    kicker: "Part 1",
    title: "Overview",
    lead: "What the part shows.",
  },
  long: {
    id: "long-overview",
    number: "20",
    kicker: "Part 20 of the reference",
    title: "A part with a long title that must wrap onto more than one line",
    lead: "One long sentence that tells the reader what the part shows and why each section is important.",
  },
};
