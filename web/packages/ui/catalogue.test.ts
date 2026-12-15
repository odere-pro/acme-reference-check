import { readdirSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { catalogue } from "./catalogue.ts";

const folders = (dir: string) =>
  readdirSync(join(import.meta.dirname, dir), { withFileTypes: true })
    .filter((entry) => entry.isDirectory())
    .map((entry) => entry.name);

describe("catalogue", () => {
  it("R-S6 lists each component and each layout once, in name order", () => {
    const names = catalogue.map((entry) => entry.name);
    expect(names).toEqual(
      [...folders("components"), ...folders("layouts")].sort(),
    );
  });

  it("R-S6 gives each entry a component and at least one fixture", () => {
    for (const entry of catalogue) {
      expect(typeof entry.component).toBe("function");
      expect(Object.keys(entry.fixtures).length).toBeGreaterThan(0);
    }
  });

  it("R-S6 gives each part case a part that the page shows, so no case is hidden", () => {
    const props = catalogue.flatMap((entry) =>
      Object.values(entry.fixtures as Record<string, Record<string, unknown>>),
    );
    const shown = new Set(
      props.filter((p) => "lead" in p).map((p) => String(p.number)),
    );
    const wanted = props.filter((p) => "part" in p).map((p) => String(p.part));
    expect(wanted.length).toBeGreaterThan(0);
    expect(wanted.every((part) => shown.has(part))).toBe(true);
  });
});
