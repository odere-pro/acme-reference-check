import type { Props } from "./Link.types.ts";

export const fixtures: Record<string, Props> = {
  default: { href: "#part-1", label: "Read the part" },
  current: {
    href: "#part-2",
    label: "Part 2",
    variant: "quiet",
    current: true,
  },
  external: {
    href: "https://example.org/",
    label: "Example site",
    external: true,
  },
  long: {
    href: "#part-1",
    label:
      "Read the full part about each step of the check and the result of each step",
  },
};
