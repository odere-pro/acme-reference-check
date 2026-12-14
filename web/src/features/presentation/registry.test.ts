import { readdirSync, readFileSync } from "node:fs";
import { describe, expect, it, vi } from "vitest";
import { widgetComponents } from "./components";
import { widgetNames, widgetOf } from "./registry";

vi.mock(
  "../../data",
  async () => import("../../data/tests/fixtures/site-data.fixtures"),
);

const PARTS = new URL("../../content/parts/", import.meta.url);

describe("widget registry", () => {
  it("R-S4 knows each widget that a part page names", () => {
    const pages = readdirSync(PARTS).filter(
      (name: string) => name.endsWith(".md") && name !== "AGENTS.md",
    );
    const named = pages.flatMap((page: string) =>
      [
        ...readFileSync(new URL(page, PARTS), "utf8").matchAll(
          /^[ \t]*\{\{([\w-]+)/gm,
        ),
      ].map((m) => m[1] ?? ""),
    );
    expect(named.length).toBeGreaterThan(0);
    expect(named.map(widgetOf)).toEqual(named);
    expect(new Set(named)).toEqual(new Set(widgetNames));
  });

  it("R-S4 stops the build on an unknown widget", () => {
    expect(() => widgetOf("chart")).toThrow(
      "the page names an unknown widget: {{chart}}",
    );
  });

  it("R-S4 has a component for each widget name", () => {
    expect(
      widgetNames.filter((name) => widgetComponents[name] === undefined),
    ).toEqual([]);
  });
});
