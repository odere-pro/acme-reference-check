import { describe, expect, it } from "vitest";
import { lastAbove, spyState } from "./scrollspy.ts";

describe("scrollspy", () => {
  it("R-S6 takes the last item whose top is above the line, else the first", () => {
    expect(lastAbove([0, 100, 400], 150)).toBe(1);
    expect(lastAbove([200, 300], 50)).toBe(0);
    expect(lastAbove([], 50)).toBe(-1);
  });

  it("R-S6 finds the part and the section in view", () => {
    const parts = [
      { top: -500, sections: [-400, -50, 300] },
      { top: 600, sections: [700] },
    ];
    expect(spyState(parts, 240)).toEqual({ part: 0, section: 1 });
  });

  it("R-S6 gives no section before the first section of the part", () => {
    expect(spyState([{ top: -10, sections: [500] }], 240)).toEqual({
      part: 0,
      section: -1,
    });
  });
});
