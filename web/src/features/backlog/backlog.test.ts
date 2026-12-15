import { describe, expect, it } from "vitest";
import { backlog, openCount } from "./backlog";

describe("backlog", () => {
  it("R-S4 keeps each group and each item with its TODO file and base", () => {
    const groups = backlog([
      {
        title: "The project",
        items: [
          { folder: "root", source: "TODO.md", base: ".", item: "Do `a`" },
          { folder: "web", source: "web/TODO.md", base: "web", item: "B" },
        ],
      },
      { title: "The site", items: [] },
    ]);
    expect(groups[0]?.items[1]).toEqual({
      label: "web",
      source: "web/TODO.md",
      base: "web",
      markdown: "B",
    });
    expect(groups.map((group) => group.title)).toEqual([
      "The project",
      "The site",
    ]);
    expect(openCount(groups)).toBe(2);
  });
});
