import { describe, expect, it } from "vitest";
import type { Dataset } from "../../data/schema";
import { goal, percent, runsOf, tiles } from "./tiles";

type EvalRow = Dataset<"evals">[number];
const row = (metric: string, extra: Partial<EvalRow> = {}): EvalRow => ({
  split: "all",
  metric,
  target: ">= 0.9",
  about: "a",
  status: "PASS",
  model: "0.950",
  hits: "19",
  total: "20",
  ci_low: "0.76",
  ci_high: "0.99",
  baseline: "",
  ...extra,
});
const evals = [row("cases_pass_all_5_runs", { status: "REPORT" })];

describe("overview tiles", () => {
  it("R-S4 writes a share as a whole percent and a target as a goal", () => {
    expect(percent(0.95)).toBe("95%");
    expect(percent(0)).toBe("0%");
    expect(percent(0.125)).toBe("12%");
    expect(percent(0.625)).toBe("62%");
    expect(percent(0.135)).toBe("14%");
    expect(goal("<= 0.2")).toBe("Goal: 20% or less");
    expect(goal(">= 1")).toBe("Goal: 100% or more");
    expect(goal("<=  0.2")).toBe("Goal: 20% or less");
    expect(() => goal("report")).toThrow("no known operator");
    expect(() => goal("<= 0.2 0.3")).toThrow("no known operator");
    expect(() => goal("<=")).toThrow("no known operator");
  });

  it("R-S4 takes the number of runs from the eval data", () => {
    expect(runsOf(evals)).toBe("5");
    expect(() => runsOf([])).toThrow("no all-runs row");
  });

  it("R-S4 maps each key metric to one tile, in the fixed order", () => {
    const key = [
      row("pass_k", { model: "0.900", target: ">= 0.9" }),
      row("recall_missing", {
        model: "1.000",
        hits: "40",
        total: "40",
        baseline: "0.475 = 19 of 40 (95% CI 0.32-0.63)",
      }),
      row("p95_latency_s", { target: "report" }),
    ];
    expect(tiles(key, evals)).toEqual([
      {
        label: "Missing information found",
        value: "100%",
        detail: "40 of 40 missing elements, over the 5 runs",
        note: "Rules alone: 48% · Goal: 90% or more",
        met: true,
      },
      {
        label: "Same right answer each time",
        value: "90%",
        detail: "Chance that a case is right in all 5 runs",
        note: "Rules alone: none · Goal: 90% or more",
        met: true,
      },
    ]);
  });
});
