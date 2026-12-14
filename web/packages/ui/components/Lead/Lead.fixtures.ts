import type { Props } from "./Lead.types.ts";

export const fixtures: Record<string, Props> = {
  default: { text: "One sentence that tells the reader what the part shows." },
  long: {
    text: "One long sentence that tells the reader what the part shows, why the part is important, and what the reader can do after they read each section of the part.",
  },
};
