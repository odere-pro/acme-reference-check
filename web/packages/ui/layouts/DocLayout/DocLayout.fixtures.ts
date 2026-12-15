import type { Props } from "./DocLayout.types.ts";

export const fixtures: Record<string, Props> = {
  default: {
    title: "A document",
    kicker: "Docs",
    leftLabel: "Documents",
    rightLabel: "On this page",
  },
  long: {
    title:
      "A document with a long title that must wrap onto more than one line",
    kicker: "The reference documents of the design system",
    leftLabel: "All the documents of the site",
    rightLabel: "All the sections on this page",
  },
};
