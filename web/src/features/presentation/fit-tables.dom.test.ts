import { describe, expect, it } from "vitest";
import { bindFit } from "./fit-tables";

describe("tables that fit", () => {
  it("R-S4 marks a table only while it is not wider than its column", () => {
    const doc = document.implementation.createHTMLDocument("");
    const prose = doc.createElement("div");
    prose.className = "prose";
    const table = doc.createElement("div");
    table.className = "ui-table";
    prose.append(table);
    doc.body.append(prose);
    let width = 100;
    Object.defineProperty(table, "scrollWidth", { get: () => width });
    Object.defineProperty(table, "clientWidth", { get: () => 100 });
    const changes: (() => void)[] = [];
    bindFit(doc, (_, change) => changes.push(change));
    expect(table.hasAttribute("data-fits")).toBe(true);
    width = 140;
    changes.forEach((change) => change());
    expect(table.hasAttribute("data-fits")).toBe(false);
  });
});
