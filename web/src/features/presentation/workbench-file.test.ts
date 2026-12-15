import { describe, expect, it } from "vitest";
import { GET } from "../../pages/design/workbench.json";

describe("workbench file", () => {
  it("R-S6 serves the workbench data of odere_ds at design/workbench.json", async () => {
    const response = GET();
    expect(response.headers.get("Content-Type")).toBe("application/json");
    const data = (await response.json()) as { pages: string[] };
    expect(data.pages).toEqual(
      expect.arrayContaining(["", "components/badge/pass/", "layouts/frame/"]),
    );
  });
});
