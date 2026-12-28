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
  Present: "pass",
  Missing: "fail",
  Conflict: "fail",
  Unclear: "warn",
  "Stated absent": "warn",
  Outdated: "warn",
};

export const spaced = (value: string): string => value.replaceAll("_", " ");

export const statusLabel = (status: string): string =>
  status.charAt(0).toUpperCase() + spaced(status.slice(1));

export function filterLabel(value: string): string {
  if (value === "PASS") return "Pass";
  if (value === "FAIL") return "Fail";
  return spaced(value);
}
