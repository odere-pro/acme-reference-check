import { describe, expect, it, vi } from "vitest";
import { GET, getStaticPaths } from "../pages/data/[name].csv";

vi.mock("./csv", () => ({
  csvFiles: { key: "metric,model\nrecall,0.9\n" },
  csvOf: (name: string) => {
    if (name !== "key") throw new Error(`site data ${name}.csv is missing`);
    return "metric,model\nrecall,0.9\n";
  },
}));

describe("site data files", () => {
  it("R-S4 writes one CSV page for each CSV file", async () => {
    expect(getStaticPaths()).toEqual([{ params: { name: "key" } }]);
    const context = { params: { name: "key" } } as unknown as Parameters<
      typeof GET
    >[0];
    const response = await GET(context);
    expect(response.headers.get("Content-Type")).toContain("text/csv");
    expect(await response.text()).toBe("metric,model\nrecall,0.9\n");
    const actual = await vi.importActual<typeof import("./csv")>("./csv");
    expect(() => actual.csvOf("nope")).toThrow(
      "site data nope.csv is missing: run uv run python scripts/site_export.py",
    );
  });
});
