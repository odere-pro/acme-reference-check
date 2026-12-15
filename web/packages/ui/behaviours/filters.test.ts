import { beforeEach, describe, expect, it } from "vitest";
import { bindFilters, countText, shows } from "./filters.ts";

function page() {
  document.body.replaceChildren();
  const bar = document.createElement("div");
  bar.dataset.count = "{shown} of {total} rows";
  const values = ["", "PASS", "slow"];
  const buttons = values.map((value) => {
    const button = document.createElement("button");
    button.dataset.value = value;
    bar.append(button);
    return button;
  });
  const count = document.createElement("output");
  bar.append(count);
  const table = document.createElement("table");
  for (const tags of ["PASS slow", "FAIL", "PASS"]) {
    const row = document.createElement("tr");
    row.dataset.tags = tags;
    table.append(row);
  }
  document.body.append(bar, table);
  return { bar, buttons, count, rows: [...table.querySelectorAll("tr")] };
}

describe("filters", () => {
  beforeEach(() => document.body.replaceChildren());

  it("R-S6 shows a row when the filter is empty or one of its tags", () => {
    expect(shows("a b", "")).toBe(true);
    expect(shows("a b", "b")).toBe(true);
    expect(shows("a b", "c")).toBe(false);
    expect(countText("{shown} of {total}", 2, 5)).toBe("2 of 5");
  });

  it("R-S6 shows all rows first and marks the first button as pressed", () => {
    const { bar, buttons, count, rows } = page();
    bindFilters(bar, rows);
    expect(buttons.map((b) => b.getAttribute("aria-pressed"))).toEqual([
      "true",
      "false",
      "false",
    ]);
    expect(rows.every((row) => !row.hidden)).toBe(true);
    expect(count.textContent).toBe("3 of 3 rows");
  });

  it("R-S6 hides the rows without the tag of the pressed button", () => {
    const { bar, buttons, count, rows } = page();
    bindFilters(bar, rows);
    buttons[2]?.click();
    expect(rows.map((row) => row.hidden)).toEqual([false, true, true]);
    expect(buttons[2]?.getAttribute("aria-pressed")).toBe("true");
    expect(count.textContent).toBe("1 of 3 rows");
  });

  it("R-S6 works without a count and without a value on a button", () => {
    const bar = document.createElement("div");
    const button = document.createElement("button");
    button.setAttribute("data-value", "");
    bar.append(button);
    const row = document.createElement("tr");
    bindFilters(bar, [row]);
    expect(row.hidden).toBe(false);
    bindFilters(document.createElement("div"), [row]);
    expect(row.hidden).toBe(false);
  });
});
