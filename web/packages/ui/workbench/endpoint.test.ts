import { describe, expect, it } from "vitest";
import { GET } from "./endpoint.ts";
import { registry, workbench } from "./registry.ts";

describe("workbench endpoint", () => {
  it("R-S6 gives the workbench data of the package as a JSON file", async () => {
    const response = GET();
    expect(response.headers.get("Content-Type")).toBe("application/json");
    const text = await response.text();
    expect(text.endsWith("}\n")).toBe(true);
    const data = JSON.parse(text) as { pages: string[] };
    expect(data).toEqual(workbench(registry));
    expect(data.pages).toContain("layouts/frame/");
  });
});
