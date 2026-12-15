import type { Props } from "./Frame.types.ts";

export const fixtures: Record<string, Props> = {
  default: { leftLabel: "Site", rightLabel: "On this page" },
  long: {
    leftLabel: "All the pages of the full site",
    rightLabel: "All the sections on this page",
  },
};
