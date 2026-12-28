import { describe, expect, it } from "vitest";
import { siteData } from "../../data/tests/fixtures/site-data.fixtures";
import { csvText, evalTables, reviewCsv } from "./table";

const evals = siteData.evals ?? [];

describe("data tables", () => {
  it("R-S4 quotes a cell with a comma, a quote or a line break", () => {
    expect(
      csvText(
        ["a", "b"],
        [
          ["x,y", 'say "z"'],
          ["1\n2", "3"],
        ],
      ),
    ).toBe('a,b\n"x,y","say ""z"""\n"1\n2",3\n');
  });

  it("R-S4 writes the cases with words for each status and no column of model misses", () => {
    const [head, , second] = reviewCsv(siteData.review ?? []).split("\n");
    expect(head).toBe(
      "id,split,tags,clinical question,current medication,ecg,recent labs,result,baseline misses",
    );
    expect(second).toBe(
      "case-02,test,stated_absent conflict,Present,Conflict,Stated absent,Missing,FAIL,2",
    );
  });

  it("R-S4 gives one eval table for each split that has rows", () => {
    const row = evals[0];
    if (row === undefined) throw new Error("the fixture has no eval row");
    const tables = evalTables([
      { ...row, split: "test", metric: "b" },
      { ...row, split: "all", metric: "a" },
    ]);
    expect(tables.map((table) => table.caption)).toEqual([
      "All cases",
      "Test split",
    ]);
    expect(tables[1]?.csv).toContain("95% CI low,95% CI high");
    expect(tables[1]?.csv).toMatch(/\nb,/);
    expect(evalTables([])).toEqual([]);
  });
});
