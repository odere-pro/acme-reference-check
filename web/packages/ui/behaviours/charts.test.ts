import { describe, expect, it } from "vitest";
import {
  bulletLayout,
  firstNumber,
  general,
  parseGoal,
  percent,
  stackLayout,
} from "./charts.ts";

describe("charts", () => {
  it("R-S6 sums the segments and places the target and the measured value", () => {
    const layout = stackLayout([0.5, 1.5], 2.0, 1.723);
    expect(general(layout.total)).toBe("2");
    expect(general(layout.target)).toBe("2");
    expect(general(layout.measured)).toBe("1.723");
    expect(layout.segments.map((s) => s.x)).toEqual(["280.0", "373.2"]);
    expect(layout.segments[1]?.w).toBe("277.5");
    expect(layout.targetX).toBe("652.7");
    expect(layout.totalX).toBe("660.7");
  });

  it("R-S6 reads the percent, the first number of a text and a goal", () => {
    expect(percent(0.95)).toBe("95%");
    expect(percent(firstNumber("0.000 (base)") ?? 1)).toBe("0%");
    expect(parseGoal(">= 0.95")).toEqual({ op: ">=", value: 0.95 });
    expect(parseGoal("<= 0.1")).toEqual({ op: "<=", value: 0.1 });
    expect(firstNumber("none")).toBeNull();
  });

  it("R-S6 rounds a half to the even percent", () => {
    expect(percent(0.125)).toBe("12%");
    expect(percent(0.135)).toBe("14%");
  });

  it("R-S6 gives each row a track, a value bar and one target mark", () => {
    const { rows, height } = bulletLayout([{ value: 182.5, target: 300 }]);
    expect(rows).toHaveLength(1);
    expect(rows[0]).toMatchObject({ y: 8, trackW: "410.0", targetX: "608.0" });
    expect(rows[0]?.valueW).toBe("199.5");
    expect(height).toBe(42);
  });

  it("R-S6 keeps a bar at 1 unit wide or more", () => {
    const { rows } = bulletLayout([{ value: 0, target: 1 }]);
    expect(rows[0]?.valueW).toBe("1.0");
  });
});
