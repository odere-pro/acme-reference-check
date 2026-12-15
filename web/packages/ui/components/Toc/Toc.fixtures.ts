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
};
