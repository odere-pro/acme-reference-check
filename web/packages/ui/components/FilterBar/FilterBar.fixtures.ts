import type { Props } from "./FilterBar.types.ts";

export const fixtures: Record<string, Props> = {
  default: {
    target: "runs",
    label: "Filter",
    count: "{shown} of {total} runs",
    filters: [
      { value: "", label: "All" },
      { value: "PASS", label: "Pass" },
      { value: "FAIL", label: "Fail" },
    ],
  },
  long: {
    target: "runs-long",
    label: "Filter the runs of the long batch",
    count: "{shown} of {total} runs in the long batch",
    filters: [
      { value: "", label: "All the runs" },
      ...Array.from({ length: 8 }, (_, i) => ({
        value: `tag-${i + 1}`,
        label: `Tag ${i + 1} with a long label`,
      })),
    ],
  },
};
