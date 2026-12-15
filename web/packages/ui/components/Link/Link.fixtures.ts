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
};
