import type { Props } from "./Figure.types.ts";

const SRC =
  "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='80'%3E%3Crect width='160' height='80' fill='gray'/%3E%3C/svg%3E";

export const fixtures: Record<string, Props> = {
  default: {
    src: SRC,
    alt: "The flow of one request",
    caption: "Figure 1: the flow.",
  },
  image: {
    src: SRC,
    alt: "The flow of one request",
    caption: "Figure 1: the flow.",
  },
  plain: { src: SRC, alt: "A diagram with no caption" },
  long: {
    src: SRC,
    alt: "A diagram of the flow of one request through each step of the check",
    caption:
      "Figure 2: the flow of one request. The request goes through each step in order, and each step writes its result before the next step starts.",
  },
};
