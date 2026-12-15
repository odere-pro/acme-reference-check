import { describe, expect, it } from "vitest";
import { fromPage } from "./links.ts";

describe("workbench links", () => {
  it("R-S6 links from one page to another with a relative path", () => {
    expect(fromPage("", "components/badge/")).toBe("components/badge/");
    expect(fromPage("components/badge/", "")).toBe("../../");
    expect(fromPage("components/badge/pass/", "layouts/frame/")).toBe(
      "../../../layouts/frame/",
    );
    expect(fromPage("", "")).toBe("./");
  });
});
