import { describe, expect, it } from "vitest";
import { CSP } from "./csp";

describe("CSP", () => {
  it("R-S5 allows only the own host and requires Trusted Types", () => {
    expect(CSP).not.toMatch(/unsafe|https?:|\*/);
    expect(CSP.startsWith("default-src 'none'; script-src 'self';")).toBe(true);
    expect(CSP.endsWith("require-trusted-types-for 'script'")).toBe(true);
  });
});
