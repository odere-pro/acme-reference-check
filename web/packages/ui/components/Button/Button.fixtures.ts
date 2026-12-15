import type { Props } from "./Button.types.ts";

export const fixtures: Record<string, Props> = {
  default: { label: "Copy" },
  plain: { label: "Copy" },
  chip: { label: "Fail", variant: "chip", pressed: false, value: "FAIL" },
  chipOn: { label: "Pass", variant: "chip", pressed: true, value: "PASS" },
  long: { label: "Copy the full text of the result to the clipboard" },
};
