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
};
