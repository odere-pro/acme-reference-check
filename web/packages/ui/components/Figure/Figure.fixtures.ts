import type { Props } from "./Figure.types.ts";

export const fixtures: Record<string, Props> = {
  image: {
    src: "/diagram.svg",
    alt: "The flow of one request",
    caption: "Figure 1: the flow.",
  },
  plain: { src: "/diagram.svg", alt: "A diagram with no caption" },
};
