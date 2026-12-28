import { describe, expect, it, vi } from "vitest";
import { textOf } from "../presentation/home";
import { groupOf, makeFilters, makeNodes } from "./make";

const MAKE = [
  { target: "test", help: "Offline tests" },
  { target: "setup", help: "Install" },
  { target: "test-model", help: "Real model" },
  { target: "web-test", help: "Vitest" },
  { target: "new-thing", help: "New" },
];

vi.mock(
  "../../data",
  async () => import("../../data/tests/fixtures/site-data.fixtures"),
);

describe("make targets", () => {
  it("R-S4 puts each target in one group, and an unknown target in Other", () => {
    expect(MAKE.map((row) => groupOf(row.target).label)).toEqual([
      "Test",
      "Set up and run",
      "Model and eval",
      "Website",
      "Other",
    ]);
  });

  it("R-S4 gives a filter only for a group that has targets", () => {
    expect(makeFilters(MAKE).map((filter) => filter.label)).toEqual([
      "All",
      "Set up and run",
      "Website",
      "Model and eval",
      "Test",
      "Other",
    ]);
    expect(makeFilters([])).toEqual([{ value: "", label: "All" }]);
  });

  it("R-S4 writes the rows in the order of the groups, with the group as the filter value", () => {
    const [table] = makeNodes(MAKE);
    if (table?.type !== "element") throw new Error("no table");
    const body = table.children[1];
    if (body?.type !== "element") throw new Error("no table body");
    expect(
      body.children.map((row) =>
        row.type === "element"
          ? [row.attrs["data-values"], textOf(row.children)]
          : [],
      ),
    ).toEqual([
      ["run", "make setupSet up and runInstall"],
      ["web", "make web-testWebsiteVitest"],
      ["eval", "make test-modelModel and evalReal model"],
      ["test", "make testTestOffline tests"],
      ["other", "make new-thingOtherNew"],
    ]);
  });
});
