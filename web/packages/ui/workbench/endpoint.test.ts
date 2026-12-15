import { describe, expect, it } from "vitest";
import { GET } from "./endpoint.ts";
import { GUIDELINES } from "./guidelines/pages.ts";
import { patterns } from "./patterns.ts";
import { registry } from "./registry-files.ts";
import { workbench } from "./registry.ts";

describe("workbench endpoint", () => {
  it("R-S6 gives the workbench data of the package as a JSON file", async () => {
    const response = GET();
    expect(response.headers.get("Content-Type")).toBe("application/json");
    const text = await response.text();
    expect(text.endsWith("}\n")).toBe(true);
    const data = JSON.parse(text) as {
      pages: string[];
      patterns: { name: string; page: string }[];
    };
    expect(data.patterns).toEqual([
      { name: "CodeCopy", page: "patterns/code-copy/" },
      { name: "FilteredTable", page: "patterns/filtered-table/" },
    ]);
    expect(data).toEqual(
      workbench(
        registry,
        patterns.map((pattern) => pattern.name),
        GUIDELINES.map((guideline) => guideline.page),
      ),
    );
    expect(data.pages).toEqual(
      expect.arrayContaining([
        "",
        "components/badge/pass/",
        "layouts/frame/",
        "patterns/filtered-table/",
      ]),
    );
  });
});
