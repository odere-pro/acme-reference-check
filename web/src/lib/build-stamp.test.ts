import { describe, expect, it } from "vitest";
import { buildStamp, stampOf } from "./build-stamp";

describe("build stamp", () => {
  it("R-S4 reads the commit and its date, and refuses other text", () => {
    expect(stampOf("0a1b2c3 2026-12-28\n")).toEqual({
      commit: "0a1b2c3",
      date: "2026-12-28",
    });
    expect(stampOf("fatal: no repository")).toBeUndefined();
  });

  it("R-S4 gives no stamp when Git does not answer", () => {
    expect(buildStamp(() => "0a1b2c3 2026-12-28")).toBeDefined();
    expect(
      buildStamp(() => {
        throw new Error("no git");
      }),
    ).toBeUndefined();
  });
});
