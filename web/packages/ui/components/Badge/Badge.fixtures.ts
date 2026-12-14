import type { Props } from "./Badge.types.ts";

export const fixtures: Record<string, Props> = {
  default: { label: "PASS", tone: "pass" },
  pass: { label: "PASS", tone: "pass" },
  fail: { label: "FAIL", tone: "fail" },
  warn: { label: "REVIEW", tone: "warn" },
  neutral: { label: "SKIP" },
  long: {
    label: "REVIEW BY A SECOND PERSON BEFORE THE NEXT RUN",
    tone: "warn",
  },
};
