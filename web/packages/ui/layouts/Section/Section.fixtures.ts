import type { Props } from "./Section.types.ts";

export const fixtures: Record<string, Props> = {
  default: { id: "setup", title: "Set up" },
  long: {
    id: "long-setup",
    title: "Set up the tools, the data and the checks before the first run",
  },
};
