import { describe, expect, it } from "vitest";
import { withBase } from "./url";

describe("withBase", () => {
  it("R-S4 joins the base and the path with one slash", () => {
    expect(withBase("/acme/", "/docs/a/")).toBe("/acme/docs/a/");
    expect(withBase("/acme", "docs/a/")).toBe("/acme/docs/a/");
  });

  it("R-S4 gives the base for an empty path", () => {
    expect(withBase("/acme", "")).toBe("/acme/");
    expect(withBase("/", "/")).toBe("/");
  });

  it("R-S4 keeps a path to another host as it is", () => {
    expect(withBase("/acme", "https://example.org/x")).toBe(
      "https://example.org/x",
    );
    expect(withBase("/acme", "#part-1")).toBe("#part-1");
  });
});
