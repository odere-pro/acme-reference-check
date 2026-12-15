import { describe, expect, it } from "vitest";
import { parseCsv, toRecords } from "./csv-table.ts";

describe("csv-table", () => {
  it("R-S6 splits the lines and the cells and keeps a comma inside quotes", () => {
    expect(parseCsv('id,note\n1,"a, b"\n2,plain\n')).toEqual([
      ["id", "note"],
      ["1", "a, b"],
      ["2", "plain"],
    ]);
  });

  it("R-S6 reads a doubled quote as one quote and an empty cell as empty", () => {
    expect(parseCsv('a,b,c\n"say ""hi""",,x')).toEqual([
      ["a", "b", "c"],
      ['say "hi"', "", "x"],
    ]);
  });

  it("R-S6 turns the rows into records by the head row", () => {
    expect(
      toRecords([
        ["id", "tags"],
        ["1", "x y"],
      ]),
    ).toEqual([{ id: "1", tags: "x y" }]);
    expect(toRecords([])).toEqual([]);
  });
});
