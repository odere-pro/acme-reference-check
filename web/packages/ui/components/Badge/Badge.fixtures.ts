import type { Props } from "./Badge.types.ts";

export const fixtures: Record<string, Props> = {
  pass: { label: "PASS", tone: "pass" },
  fail: { label: "FAIL", tone: "fail" },
  warn: { label: "REVIEW", tone: "warn" },
  neutral: { label: "SKIP" },
};
