import type { BadgeProps } from "@odere-pro/ui-components-kit-core";

export type BadgeTone = NonNullable<BadgeProps["tone"]>;

export const RESULT_TONES: Record<string, BadgeTone> = {
  PASS: "pass",
  FAIL: "fail",
  REVIEW: "warn",
  REPORT: "neutral",
  SKIP: "neutral",
};

export const STATUS_TONES: Record<string, BadgeTone> = {
  ...RESULT_TONES,
  present: "pass",
  missing: "fail",
  conflict: "fail",
  unclear: "warn",
  stated_absent: "warn",
  outdated: "warn",
};

export function filterLabel(value: string): string {
  if (value === "PASS") return "Pass";
  if (value === "FAIL") return "Fail";
  return value.replaceAll("_", " ");
}

export function spacedHead(csv: string): string {
  return csv.replace(/^[^\n]*/, (head) => head.replaceAll("_", " "));
}
